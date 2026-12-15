#!/usr/bin/env python3
"""OpenRPGMaker Clean-Slate Derek Yu Pixel Craft Pipeline (ZERO Old References).

Implements Derek Yu's pixel-art fundamentals (https://www.derekyu.com/makegames/pixelart.html)
as a unified, ground-up GBA pixel-art generator, native-grid recoverer, deterministic
post-polisher, 4-frame idle strip baker, and mechanical linter for Astra Horizon.

ZERO old art is ever passed as a reference. Every asset pillar is authored fresh from
original visual-bible briefs; only newly generated fresh assets within the same run are
used to lock cross-surface identity (new bust -> new expressions & new battle trainer;
new starters -> new title art).

Subcommands:
  busts      Draw 8 fresh 64x64 base busts (refs=[]) + 4 locked expressions + 48x48 faces
  trainers   Draw fresh 64x64 hero (back + 4f throw + orb) & 10 opponent battle trainers
  monsters   Draw fresh 64x64 front+back pairs for all 60 species (refs=[])
  bake-idle  Bake crisp 256x64 4-frame integer-pixel GBA idle strips for all 60 species
  scenes     Draw fresh 240x160 GBA Title, Intro Meadow, 6 Opening Cutscenes & 8 Battle BGs
  lint       Print Derek Yu craft metrics for a PNG or directory
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/home/main/char-gen-v3")
from chargen_v3 import bust64 as B  # type: ignore
from chargen_v3 import portraits as P  # type: ignore

ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = Path("/tmp/derekyu-clean-slate")

DEREK_YU_SPRITE_RULES = (
    "STRICT DEREK YU PIXEL ART CRAFT (GBA Pokemon Emerald / Fire Emblem master pixel art): "
    "Draw as REAL native 64x64 pixel art where EVERY art pixel is a crisp, chunky solid square "
    "(16x16 screen pixels per art pixel — NEVER fine high-res lines, ZERO anti-aliasing to background, ZERO blur, ZERO smooth gradients). "
    "1) SILHOUETTE & CHARM: Bold, instantly iconic GBA anime-pixel silhouette with appealing proportions. "
    "2) CLEAN 1px LINE ART: Smooth continuous curves with monotonic pixel steps (e.g. 3-2-1-1-2-3), ZERO jaggies, ZERO clunky double-pixel corners. "
    "3) CLAY-FORM SHADING: Sculpt solid 3D forms from ONE TOP-LEFT light source with crisp cast shadows (NEVER flat, NEVER pillow-shaded). "
    "4) HUE-SHIFTED PALETTE: Intentional 14 to 16 colors — highlights shift warm golden, shadows shift cool plum/indigo, ZERO pure #000000 black. "
    "5) SELECTIVE OUTLINING (SELOUT): Sunlit top-left outer edges use medium-dark local hue color; shadowed bottom-right edges use deep rich tinted ink; interior seams use soft mid-tones. "
    "6) ZERO ORPHAN NOISE: Clean solid color clusters, ZERO stray 1px speckles, ZERO muddy dithering. "
    "CRITICAL BACKGROUND RULE: 100% flat uniform solid pure magenta #FF00FF background MUST touch the SINGLE 1-art-pixel outer sprite contour directly on EVERY side! "
    "STRICTLY FORBIDDEN: ZERO dark sticker border, ZERO thick dark aura/cushion/halo, ZERO dark vignette, ZERO drop shadow, ZERO background card/box!"
)

DEREK_YU_SCENE_RULES = (
    "AUTHENTIC GBA GOLDEN-ERA PIXEL ART SCENE (Pokemon Emerald / Golden Sun / Mother 3 master pixel art): "
    "Hand-crafted native 240x160 pixel-art illustration with crisp 1px pixel clusters, intentional 32-to-48 color GBA palette, "
    "hue-shifted warm sunlight highlights and cool teal/indigo shadows, clean subtle Bayer dithering ONLY in sky/water transitions, "
    "ZERO modern soft airbrush, ZERO blur, ZERO photorealistic noise, ZERO text, ZERO UI borders, ZERO watermarks, full edge-to-edge art."
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. Clean Native-Grid Recovery & Derek Yu Deterministic Post-Polisher
# ─────────────────────────────────────────────────────────────────────────────
def _luminance(rgb: np.ndarray) -> np.ndarray:
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def _erase_border_bg(im: Image.Image, tol: float = 52.0) -> Image.Image:
    """Flood-fill remove flat outer background connected to image border (exact border median)."""
    arr = np.array(im.convert("RGBA"))
    h, w = arr.shape[:2]
    rgb = arr[..., :3].astype(np.float32)
    border = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]], axis=0)
    bg = np.median(border, axis=0)
    dist = np.sqrt(((rgb - bg) ** 2).sum(axis=-1))
    is_bg_like = dist < tol

    visited = np.zeros((h, w), dtype=bool)
    queue: list[tuple[int, int]] = []
    for x in range(w):
        if is_bg_like[0, x]:
            visited[0, x] = True
            queue.append((0, x))
        if is_bg_like[h - 1, x]:
            visited[h - 1, x] = True
            queue.append((h - 1, x))
    for y in range(h):
        if is_bg_like[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            queue.append((y, 0))
        if is_bg_like[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            queue.append((y, w - 1))

    qi = 0
    while qi < len(queue):
        y, x = queue[qi]
        qi += 1
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg_like[ny, nx]:
                visited[ny, nx] = True
                queue.append((ny, nx))

    arr[visited, 3] = 0
    # Defringe 1px magenta-tinted outer pixels
    alpha = arr[..., 3] > 0
    if bg[0] > 180 and bg[2] > 180 and bg[1] < 90:
        mag_fringe = alpha & (rgb[..., 0] > 170) & (rgb[..., 2] > 160) & (rgb[..., 1] < 95)
        adj_bg = np.zeros((h, w), dtype=bool)
        adj_bg[1:, :] |= ~alpha[:-1, :]
        adj_bg[:-1, :] |= ~alpha[1:, :]
        adj_bg[:, 1:] |= ~alpha[:, :-1]
        adj_bg[:, :-1] |= ~alpha[:, 1:]
        arr[mag_fringe & adj_bg, 3] = 0

    arr[arr[..., 3] < 128] = (0, 0, 0, 0)
    arr[arr[..., 3] >= 128, 3] = 255
    return Image.fromarray(arr, "RGBA")


def recover_grid_clean(raw: Image.Image) -> Image.Image:
    import io
    buf = io.BytesIO()
    raw.convert("RGB").save(buf, format="PNG")
    buf.seek(0)
    nat, _meta = B.native_grid(buf)
    rgba = _erase_border_bg(nat, tol=56.0)
    # Remove tiny detached floating specks (< 0.8% of largest component)
    arr = np.array(rgba)
    alpha = arr[..., 3] > 0
    h, w = alpha.shape
    visited = np.zeros((h, w), dtype=bool)
    comps: list[list[tuple[int, int]]] = []
    for y in range(h):
        for x in range(w):
            if alpha[y, x] and not visited[y, x]:
                comp: list[tuple[int, int]] = []
                stack = [(y, x)]
                visited[y, x] = True
                while stack:
                    cy, cx = stack.pop()
                    comp.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < h and 0 <= nx < w and alpha[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                stack.append((ny, nx))
                comps.append(comp)
    if comps:
        biggest = max(len(c) for c in comps)
        min_keep = max(8, int(biggest * 0.015))
        for c in comps:
            if len(c) < min_keep:
                for cy, cx in c:
                    arr[cy, cx] = (0, 0, 0, 0)
    return Image.fromarray(arr, "RGBA")


def fit_to_64(nat: Image.Image, target_max: int = 56, bottom_y: int = 62, pad_top: int | None = None) -> Image.Image:
    im = nat.convert("RGBA")
    bbox = im.getbbox()
    if not bbox:
        return Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    crop = im.crop(bbox)
    cw, ch = crop.size
    scale = min(1.0, target_max / max(cw, ch))
    nw, nh = max(1, round(cw * scale)), max(1, round(ch * scale))
    if (nw, nh) != (cw, ch):
        crop = crop.resize((nw, nh), Image.NEAREST)
    out = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    x0 = (64 - nw) // 2
    if pad_top is not None:
        y0 = max(0, min(64 - nh, pad_top))
    else:
        y0 = max(1, min(64 - nh, bottom_y - nh))
    out.paste(crop, (x0, y0), crop)
    return out


def derekyu_polish_64(img: Image.Image, max_colors: int = 16, apply_selout: bool = True) -> Image.Image:
    arr = np.array(img.convert("RGBA"))
    arr[arr[..., 3] < 128] = (0, 0, 0, 0)
    arr[arr[..., 3] >= 128, 3] = 255
    alpha = arr[..., 3] > 0

    # 1. Ban pure #000000 -> rich GBA indigo-plum ink (#1C1628)
    pure_black = alpha & (arr[..., 0] < 14) & (arr[..., 1] < 14) & (arr[..., 2] < 18)
    arr[pure_black, :3] = (28, 22, 40)

    # 2. Gentle 1px interior orphan denoiser (never erase eye highlights!)
    h, w = alpha.shape
    cleaned = arr.copy()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if not alpha[y, x]:
                continue
            if not (alpha[y - 1, x] and alpha[y + 1, x] and alpha[y, x - 1] and alpha[y, x + 1]):
                continue
            px = tuple(int(v) for v in arr[y, x, :3])
            if px[0] > 215 and px[1] > 215 and px[2] > 205:
                continue  # preserve crisp eye catchlights
            n4 = [tuple(int(v) for v in arr[y + dy, x + dx, :3]) for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))]
            if px in n4:
                continue
            counts: dict[tuple[int, int, int], int] = {}
            for c in n4:
                counts[c] = counts.get(c, 0) + 1
            best_c, best_n = max(counts.items(), key=lambda kv: kv[1])
            if best_n >= 3:
                cleaned[y, x, :3] = best_c
    arr = cleaned

    # 3. Light-reactive Selout on top-left sunlit outer silhouette
    if apply_selout:
        alpha = arr[..., 3] > 0
        out = arr.copy()
        for y in range(h):
            for x in range(w):
                if not alpha[y, x]:
                    continue
                top_bg = (y == 0) or (not alpha[y - 1, x])
                left_bg = (x == 0) or (not alpha[y, x - 1])
                bot_bg = (y == h - 1) or (not alpha[y + 1, x])
                right_bg = (x == w - 1) or (not alpha[y, x + 1])
                if not (top_bg or left_bg) or (bot_bg and right_bg):
                    continue
                lum = float(_luminance(arr[y, x, :3]))
                if lum >= 58:
                    continue
                inner = []
                for dy, dx in ((1, 0), (0, 1), (1, 1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and alpha[ny, nx]:
                        il = float(_luminance(arr[ny, nx, :3]))
                        if il > 68:
                            inner.append(arr[ny, nx, :3].astype(np.float32))
                if inner:
                    avg = np.mean(inner, axis=0)
                    sel = np.clip(avg * 0.48 + np.array([10.0, 6.0, 14.0]), 32, 168)
                    out[y, x, :3] = sel.astype(np.uint8)
        arr = out

    # 4. Crisp GBA palette lock (no dithering)
    pol = Image.fromarray(arr, "RGBA")
    pol = B.shared_palette([pol], max_colors)[0]
    a2 = np.array(pol)
    a2[a2[..., 3] < 128] = (0, 0, 0, 0)
    a2[a2[..., 3] >= 128, 3] = 255
    pb2 = (a2[..., 3] > 0) & (a2[..., 0] < 14) & (a2[..., 1] < 14) & (a2[..., 2] < 18)
    a2[pb2, :3] = (28, 22, 40)
    return Image.fromarray(a2, "RGBA")


def derekyu_metrics(img: Image.Image) -> dict[str, Any]:
    arr = np.array(img.convert("RGBA"))
    alpha = arr[..., 3] > 0
    partial = int(((arr[..., 3] > 0) & (arr[..., 3] < 255)).sum())
    if not alpha.any():
        return {"empty": True}
    rgb = arr[alpha, :3]
    colors = len(set(map(tuple, rgb.tolist())))
    pure_black = int(((rgb[:, 0] == 0) & (rgb[:, 1] == 0) & (rgb[:, 2] == 0)).sum())
    h, w = alpha.shape
    orphans = 0
    tl_out, br_out = [], []
    for y in range(h):
        for x in range(w):
            if not alpha[y, x]:
                continue
            top_bg = (y == 0) or (not alpha[y - 1, x])
            left_bg = (x == 0) or (not alpha[y, x - 1])
            bot_bg = (y == h - 1) or (not alpha[y + 1, x])
            right_bg = (x == w - 1) or (not alpha[y, x + 1])
            lum = float(_luminance(arr[y, x, :3]))
            if (top_bg or left_bg) and not (bot_bg or right_bg):
                tl_out.append(lum)
            elif (bot_bg or right_bg) and not (top_bg or left_bg):
                br_out.append(lum)
            if 0 < y < h - 1 and 0 < x < w - 1:
                c = tuple(arr[y, x, :3].tolist())
                same = any(
                    alpha[y + dy, x + dx] and tuple(arr[y + dy, x + dx, :3].tolist()) == c
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if not same:
                    orphans += 1
    selout_delta = round(float(np.mean(tl_out) - np.mean(br_out)), 1) if tl_out and br_out else 0.0
    return {
        "size": list(img.size),
        "colors": colors,
        "pureBlack": pure_black,
        "partialAlpha": partial,
        "orphans": orphans,
        "seloutDelta": selout_delta,
    }


def _split_pair_raw(full: Image.Image) -> tuple[Image.Image, Image.Image]:
    fa = np.array(full).astype(int)
    border_px = np.concatenate([fa[0], fa[-1], fa[:, 0], fa[:, -1]])
    bg_med = np.median(border_px, axis=0)
    is_bg = np.sqrt(((fa - bg_med) ** 2).sum(axis=-1)) < 68
    col_ink = (~is_bg).sum(axis=0)
    mid_lo, mid_hi = int(full.width * 0.36), int(full.width * 0.64)
    split_x = mid_lo + int(np.argmin(col_ink[mid_lo:mid_hi]))
    return full.crop((0, 0, split_x, full.height)), full.crop((split_x, 0, full.width, full.height))


# ─────────────────────────────────────────────────────────────────────────────
# 2. PILLAR A — Fresh 8 Cast Portraits & Busts (64x64 + 48x48, ZERO Old Ref!)
# ─────────────────────────────────────────────────────────────────────────────
CAST_BIBLE: dict[str, dict[str, str]] = {
    "hero": {
        "name": "주인공",
        "brief": (
            "Cheerful 12-year-old coastal Pokemon trainer boy, front-3/4 bust portrait. "
            "Bright sky-blue cap with crisp white front panel and bold yellow star emblem, spiky dark-navy hair, "
            "big clear warm amber eyes, calm friendly closed-mouth smile, clean teal jacket collar with golden-amber scarf."
        ),
    },
    "mom": {
        "name": "엄마",
        "brief": (
            "Kind warm mother in her early 30s, front-3/4 bust portrait. "
            "Warm chestnut-brown hair in a clean side braid with a tiny white flower clip, "
            "big gentle hazel-green eyes, warm closed-mouth smile, clean coral-terracotta cardigan over cream collar."
        ),
    },
    "professor": {
        "name": "한별 박사",
        "brief": (
            "Friendly charismatic coastal Pokemon professor in his 30s, front-3/4 bust portrait. "
            "Clean spiky silver-blue hair, bright cheerful sky-blue eyes, clean-shaven warm closed-mouth smile, "
            "crisp white lab coat collar over a solid deep-teal turtleneck sweater."
        ),
    },
    "nurse": {
        "name": "치유사",
        "brief": (
            "Sweet cheerful Pokemon center healer girl in her early 20s, front-3/4 bust portrait. "
            "Soft rose-pink bob hair, crisp white nurse cap with bold red cross emblem, "
            "big sparkling aqua eyes, gentle closed-mouth smile, clean white tunic with mint collar."
        ),
    },
    "naru": {
        "name": "나루",
        "brief": (
            "Spirited 12-year-old rival boy, front-3/4 bust portrait. "
            "Bold spiky flame-orange hair with chunky dark-slate goggles resting on forehead, "
            "sharp lively emerald eyes, confident closed-mouth smirk, crisp red-and-navy sport jacket collar with yellow trim."
        ),
    },
    "yurim": {
        "name": "유림",
        "brief": (
            "Serene 19-year-old Grass Gym Leader woman, front-3/4 bust portrait. "
            "Clean emerald-green hair in a side braid with one crisp white blossom, "
            "calm warm amber eyes, gentle closed-mouth smile, clean forest-green leaf capelet with gold clasp over cream top."
        ),
    },
    "muyeong": {
        "name": "무영",
        "brief": (
            "Cool enigmatic 26-year-old Team Eclipse commander man, front-3/4 bust portrait. "
            "Sleek swept-back dark-violet hair with one bold silver front lock, "
            "sharp amethyst eyes, calm serious closed-mouth expression, crisp high-collared indigo coat with lavender cravat."
        ),
    },
    "agent": {
        "name": "그늘단 요원",
        "brief": (
            "Cheeky 18-year-old Team Eclipse scout grunt, front-3/4 bust portrait. "
            "Charcoal-purple beret cap with bold silver crescent moon badge, messy dark-brown bangs, "
            "sharp teal eyes, smug closed-mouth smirk, clean dark-plum turtleneck collar."
        ),
    },
}

TRUE_64_PORTRAIT_RULES = (
    "CRITICAL LOW-RES 64x64 PIXEL ART RULE (ZERO MUSH, ZERO MICRO-DETAILS): "
    "You MUST draw on a TINY 64x64 pixel grid (ONLY 64 pixels across the ENTIRE square image — each art pixel MUST be a GIANT visible 20x20-screen-pixel square block!). "
    "DO NOT draw 128x128 or fine pixel art! Think GBA Stardew Valley / Pokemon Mystery Dungeon / Mother 3 64x64 dialogue portrait: "
    "1) LARGE CLEAN FLAT COLOR CLUSTERS (2 to 3 shading tones per hair/skin/cloth area, ZERO noisy speckles, ZERO fine strands, ZERO tiny textures). "
    "2) BOLD READABLE FACE: Eyes are simple crisp 4x5 art-pixel anime eyes with a clear 1px white highlight dot; clean simple 1px mouth; zero clutter around nose/cheeks. "
    "3) CRISP CONTINUOUS 1px OUTER OUTLINE (rich dark indigo-plum #241C34, ZERO pure #000000 black) touching the flat #FF00FF magenta background directly! "
    "4) FRAMING: Head centered horizontally with 2 to 4 art-pixels of pure #FF00FF magenta above the top of head/hat; shoulders extending cleanly to the bottom edge; head NEVER touches left or right edges. "
    "5) STRICT 14-to-16 COLOR PALETTE, ZERO anti-aliasing, ZERO blur, ZERO dark sticker halo."
)


def _crop_face48(bust64: Image.Image) -> Image.Image:
    f48, _ = B.extract_face48(bust64)
    return f48


def run_busts(concurrency: int = 4, force: bool = False, only: list[str] | None = None) -> None:
    cache = CACHE_DIR / "busts_v2"
    cache.mkdir(parents=True, exist_ok=True)
    out_root = ROOT / "public/assets/emerald-monster/cast-pixel64"
    cids = only if only else list(CAST_BIBLE.keys())

    # Stage 1: Generate TRUE 1:1 64x64 Base Busts (ZERO old references, hard native-resolution gate <= 72px!)
    def do_base(cid: str):
        t0 = time.time()
        spec = CAST_BIBLE[cid]
        raw_p = cache / f"raw_{cid}_base.png"
        best_nat: Image.Image | None = None
        best_span = 9999
        for attempt in range(3):
            extra = "" if attempt == 0 else (
                f" RETRY #{attempt}: Previous attempt had pixels TOO SMALL/FINE! "
                "MAKE EVERY PIXEL SQUARE 2X BIGGER AND CHUNKIER! Draw a true retro 48x48 to 60x60 pixel-art icon blown up huge to fill the canvas!"
            )
            prompt = (
                f"Create a brand-new original TRUE 64x64 GBA pixel-art dialogue bust portrait of {spec['brief']} "
                "SINGLE portrait centered on 100% flat solid pure magenta #FF00FF background. "
                f"{TRUE_64_PORTRAIT_RULES}{extra}"
            )
            if force or attempt > 0 or not raw_p.exists():
                raw_bytes = P._generate_with_retry(f"bust64-base-{cid}-a{attempt}", prompt, [], "1024x1024")
                raw_p.write_bytes(raw_bytes)
            nat = recover_grid_clean(Image.open(raw_p).convert("RGB"))
            bb = nat.getbbox()
            span = max(bb[2] - bb[0], bb[3] - bb[1]) if bb else 999
            if span < best_span:
                best_span = span
                best_nat = nat
            if 44 <= span <= 72:
                break
            print(f"[bust-base:{cid:10s}] attempt {attempt} too fine (ink_span={span}px > 72px) -> retrying chunkier!", flush=True)

        assert best_nat is not None
        # Exact 1:1 copy if <= 62px, or outline-preserving mode_resize if 63..72px!
        b64, info = B.place_bust(best_nat, N=64)
        b64 = derekyu_polish_64(b64, max_colors=16, apply_selout=False)
        dest = out_root / cid
        dest.mkdir(parents=True, exist_ok=True)
        b64.save(dest / "bust-base.png", optimize=True)
        _crop_face48(b64).save(dest / "face48-base.png", optimize=True)
        m = derekyu_metrics(b64)
        print(f"[bust-base:{cid:10s}] {time.time()-t0:5.1f}s | ink_span={best_span}px f={info['f']:.2f} | col={m['colors']} orph={m['orphans']}", flush=True)
        return cid, m

    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        futs = {ex.submit(do_base, cid): cid for cid in cids}
        for fut in as_completed(futs):
            fut.result()

    # Stage 2: Exact 8x-locked 2x2 Quad Face-Only Expression Edit (0/4096 pixel drift, ZERO mush!)
    def do_exprs(cid: str):
        t0 = time.time()
        dest = out_root / cid
        b64 = Image.open(dest / "bust-base.png").convert("RGBA")
        # Tile 4 exact 8x (512x512) copies of OUR brand-new 1:1 64x64 base bust into a 1024x1024 2x2 quad
        bg = Image.new("RGBA", (64, 64), (255, 0, 255, 255))
        bg.alpha_composite(b64)
        sub512 = bg.convert("RGB").resize((512, 512), Image.NEAREST)
        quad_in = Image.new("RGB", (1024, 1024), (255, 0, 255))
        quad_in.paste(sub512, (0, 0))
        quad_in.paste(sub512, (512, 0))
        quad_in.paste(sub512, (0, 512))
        quad_in.paste(sub512, (512, 512))
        quad_in_p = cache / f"quad_in_{cid}.png"
        quad_in.save(quad_in_p, optimize=True)

        raw_q = cache / f"raw_{cid}_quad.png"
        prompt = (
            "Edit this exact 2x2 pixel-art portrait grid (4 copies of the SAME 64x64 sprite at exact 8x pixel scale on #FF00FF magenta). "
            "PIXEL-LOCKED FACE-ONLY EDIT: Keep every single pixel of hair, hat, head outline, ears, neck, clothes, shoulders, background, and the 8x pixel grid 100% BIT-FOR-BIT IDENTICAL in all 4 quadrants! "
            "Change ONLY the eyes, eyebrows, and mouth in each quadrant using the SAME palette colors and SAME chunky 8x pixel blocks: "
            "TOP-LEFT: HAPPY (joyful smiling eyes ^ ^ or bright grin, happy open smile). "
            "TOP-RIGHT: SAD (worried upturned inner eyebrows, downcast watery/sad eyes, small frown). "
            "BOTTOM-LEFT: ANGRY (sharp furrowed eyebrows slanted inward, fierce determined eyes, tense gritted/scowling mouth). "
            "BOTTOM-RIGHT: SURPRISED (raised eyebrows, wide round eyes, small open 'o' mouth). "
            "ZERO shift, ZERO rescaling, ZERO blur, ZERO text, ZERO divider lines."
        )
        if force or not raw_q.exists():
            raw_bytes = P._generate_with_retry(f"bust64-quad-{cid}", prompt, [quad_in_p], "1024x1024")
            raw_q.write_bytes(raw_bytes)

        qim = Image.open(raw_q).convert("RGB")
        hw, hh = qim.width // 2, qim.height // 2
        qboxes = {
            "happy": (0, 0, hw, hh),
            "sad": (hw, 0, hw * 2, hh),
            "angry": (0, hh, hw, hh * 2),
            "surprised": (hw, hh, hw * 2, hh * 2),
        }
        expr_imgs = [b64]
        expr_names = ["base"]
        for ename, box in qboxes.items():
            cell512 = qim.crop(box)
            if cell512.size != (512, 512):
                cell512 = cell512.resize((512, 512), Image.NEAREST)
            e64 = B.sample_exact_64_from_512(cell512)
            # Lock everything outside the face box BIT-FOR-BIT to b64!
            fo64 = B.face_only_64(b64, e64, tuple(B.ASTRA_RULES["faceBox"]))
            expr_imgs.append(fo64)
            expr_names.append(ename)

        locked = B.shared_palette(expr_imgs, 16)
        f48_base, crop_xy = B.extract_face48(locked[0])
        for ename, lim in zip(expr_names, locked):
            lim.save(dest / f"bust-{ename}.png", optimize=True)
            f48 = f48_base if ename == "base" else B.extract_face48(lim, fixed_crop=crop_xy)[0]
            f48.save(dest / f"face48-{ename}.png", optimize=True)
        if cid == "muyeong":
            locked[0].save(dest / "bust-serious.png", optimize=True)
        print(f"[bust-expr:{cid:10s}] {time.time()-t0:5.1f}s | saved 5 pixel-locked 64x64 busts + 5 48x48 faces", flush=True)

    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        futs = {ex.submit(do_exprs, cid): cid for cid in cids}
        for fut in as_completed(futs):
            fut.result()

    # Build QA sheet (8 rows x 5 expressions at 2x = 128px each)
    exprs = ["base", "happy", "sad", "angry", "surprised"]
    qa = Image.new("RGBA", (len(exprs) * 136 + 110, len(cids) * 140 + 24), (24, 30, 42, 255))
    draw = ImageDraw.Draw(qa)
    for r, cid in enumerate(cids):
        y = 14 + r * 140
        draw.text((12, y + 54), cid, fill=(235, 242, 255, 255))
        for c, ex_name in enumerate(exprs):
            x = 104 + c * 136
            if r == 0:
                draw.text((x + 36, 2), ex_name, fill=(170, 195, 230, 255))
            p = out_root / cid / f"bust-{ex_name}.png"
            if p.exists():
                qa.alpha_composite(Image.open(p).convert("RGBA").resize((128, 128), Image.NEAREST), (x, y + 8))
    qa_p = cache / "busts_qa_sheet.png"
    qa.save(qa_p)
    print(f"BUSTS ({len(cids)} cast x 5 exprs) DONE -> {qa_p}", flush=True)


# ─────────────────────────────────────────────────────────────────────────────
# 3. PILLAR B — Fresh 11 Battle Trainers (Hero back+throw + 10 opponents)
#    Named characters reference ONLY our brand-new Pillar A busts!
# ─────────────────────────────────────────────────────────────────────────────
TRAINER_BIBLE: dict[str, dict[str, Any]] = {
    "astra_naru": {
        "bust": "naru",
        "brief": (
            "Full-body 64x64 GBA Pokemon Emerald battle sprite of the fiery 12-year-old rival boy 'Naru' matching the bust portrait's exact face, flame-orange spiky hair, forehead goggles, and crimson-and-navy windbreaker. "
            "Dynamic confident 3/4 stance facing front-left, one hand pointing forward holding a red-and-white capture orb, dark shorts, sporty crimson sneakers."
        ),
    },
    "astra_yurim": {
        "bust": "yurim",
        "brief": (
            "Full-body 64x64 GBA Pokemon Emerald battle sprite of the serene 19-year-old Grass Gym Leader 'Yurim' matching the bust portrait's exact emerald-jade braided hair with white flower, forest-green botanical capelet, and golden clasp. "
            "Graceful poised 3/4 stance facing front-left, cream skirt, tall warm leather boots, holding a glowing leaf-accented capsule."
        ),
    },
    "astra_muyeong": {
        "bust": "muyeong",
        "brief": (
            "Full-body 64x64 GBA Pokemon Emerald battle sprite of the enigmatic Team Eclipse Commander 'Muyeong' matching the bust portrait's swept-back midnight-violet hair with silver streak, crimson-amethyst eyes, and aristocratic obsidian-indigo high-collared coat with lavender cravat. "
            "Commanding dramatic 3/4 stance facing front-left, long coat tails billowing slightly, silver-buckled tall boots."
        ),
    },
    "astra_agent": {
        "bust": "agent",
        "brief": (
            "Full-body 64x64 GBA Pokemon Emerald battle sprite of the mischievous Team Eclipse Scout Grunt matching the bust portrait's charcoal-purple crescent beret, messy espresso hair, and dark-plum tactical top with silver chevron. "
            "Cocky leaning 3/4 battle stance facing front-left, dark utility pants, fingerless gloves, tossing a dark orb in one hand."
        ),
    },
    "astra_researcher": {
        "bust": None,
        "brief": (
            "Full-body 64x64 GBA Pokemon Emerald battle sprite of a young coastal field researcher in his 20s. "
            "Messy slate-violet hair, bright glasses, crisp white field lab coat over an olive knit vest, holding a wooden clipboard in one hand and adjusting glasses with the other, khaki field trousers and sturdy boots, 3/4 battle pose facing front-left."
        ),
    },
    "astra_stroll_boy": {
        "bust": None,
        "brief": (
            "Full-body 64x64 GBA Pokemon Emerald battle sprite of a cheerful 10-year-old youngster trainer boy. "
            "Backwards sunny-yellow cap, tousled brown hair, cobalt-blue striped t-shirt, khaki cargo shorts, energetic sneakers, leaning forward eagerly in a classic youngster 3/4 battle pose facing front-left."
        ),
    },
    "astra_tamer": {
        "bust": None,
        "brief": (
            "Full-body 64x64 GBA Pokemon Emerald battle sprite of a lively teenage island monster tamer girl. "
            "High chestnut ponytail with red hairband, coral-orange adventure vest over white tee, denim shorts, canvas explorer satchel, confident hand-on-hip 3/4 battle pose facing front-left."
        ),
    },
    "astra_gardener": {
        "bust": None,
        "brief": (
            "Full-body 64x64 GBA Pokemon Emerald battle sprite of a gentle botanical greenhouse gardener girl. "
            "Woven straw sunhat with green ribbon, warm chestnut bob hair, sage canvas apron over a cream sundress, holding a small watering can and glowing bud, 3/4 battle pose facing front-left."
        ),
    },
    "astra_vine_keeper": {
        "bust": None,
        "brief": (
            "Full-body 64x64 GBA Pokemon Emerald battle sprite of a nimble forest ranger / vine keeper youth. "
            "Dark forest bandana, warm olive tunic with leather shoulder guard, rolled cargo pants, sturdy trail boots, dynamic crouched-ready 3/4 battle pose facing front-left."
        ),
    },
    "astra_trainee": {
        "bust": None,
        "brief": (
            "Full-body 64x64 GBA Pokemon Emerald battle sprite of a spirited coastal gym apprentice boy. "
            "Spiky dark-teal hair, white-and-emerald sleeveless dojo vest with yellow waist sash, dark athletic pants, martial fists raised in a determined 3/4 battle stance facing front-left."
        ),
    },
}


def _make_orb_8x8() -> Image.Image:
    """Crisp 8x8 GBA Derek Yu pixel capture orb (zero pure black, top-left sunlit highlight)."""
    rows = [
        "..OOOO..",
        ".ORHHRR.",
        "ORHHRRRO",
        "OODWWDOO",
        "OOWWWDOO",
        "OOWWWSSO",
        ".OSSSSO.",
        "..OOOO..",
    ]
    pal = {
        ".": (0, 0, 0, 0),
        "O": (36, 30, 52, 255),
        "R": (224, 64, 56, 255),
        "H": (252, 136, 108, 255),
        "D": (56, 48, 76, 255),
        "W": (248, 248, 240, 255),
        "S": (184, 196, 212, 255),
    }
    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            im.putpixel((x, y), pal[ch])
    return im


def run_trainers(concurrency: int = 4, force: bool = False, only: list[str] | None = None) -> None:
    cache = CACHE_DIR / "trainers"
    cache.mkdir(parents=True, exist_ok=True)
    bust_root = ROOT / "public/assets/emerald-monster/cast-pixel64"
    out_root = ROOT / "public/assets/battle-trainers"

    # 1. Hero back (64x64) + 4-frame throw strip (256x64) + orb (8x8)
    if not only or "astra_hero" in only:
        t0 = time.time()
        hdir = out_root / "astra_hero"
        hdir.mkdir(parents=True, exist_ok=True)
        # Step 1a: Standalone crisp 64x64 GBA BACK-VIEW trainer sprite (ZERO front-face confusion!)
        raw_back_p = cache / "raw_astra_hero_back.png"
        best_nat: Image.Image | None = None
        best_span = 9999
        for attempt in range(3):
            extra = "" if attempt == 0 else " RETRY: Make pixel squares 2X CHUNKIER (true 60x60 pixel grid max)!"
            back_prompt = (
                "Create a SINGLE classic GBA Pokemon Emerald PLAYER BATTLE BACK-SPRITE (64x64 native pixel art, WAIST-UP seen from BEHIND-LEFT looking away toward the TOP-RIGHT — we see the BACK of his head, cap, backpack, and shoulders, NOT his front face!). "
                "CHARACTER: 12-year-old coastal trainer boy wearing a bright sky-blue baseball cap (white front panel & yellow star slightly visible at right brim), dark-navy spiky hair sticking out under the back of the cap, "
                "teal-and-cream adventure jacket, golden-amber scarf trailing to the left, sturdy brown explorer backpack with cream straps, right hand raised slightly ready to pitch a small red-and-white capture orb. "
                "FRAMING: Waist-up sprite whose bottom edge sits flush against the bottom of the 64x64 canvas, centered horizontally, 4 to 8 art pixels of pure #FF00FF magenta above the cap. "
                "SINGLE character on 100% flat solid pure magenta #FF00FF background. "
                f"{TRUE_64_PORTRAIT_RULES}{extra}"
            )
            if force or attempt > 0 or not raw_back_p.exists():
                raw_bytes = P._generate_with_retry(f"trainer-astra_hero-back-a{attempt}", back_prompt, [], "1024x1024")
                raw_back_p.write_bytes(raw_bytes)
            nat = recover_grid_clean(Image.open(raw_back_p).convert("RGB"))
            bb = nat.getbbox()
            span = max(bb[2] - bb[0], bb[3] - bb[1]) if bb else 999
            if span < best_span:
                best_span = span
                best_nat = nat
            if 44 <= span <= 72:
                break
        assert best_nat is not None
        back64 = fit_to_64(best_nat, target_max=60, bottom_y=64)
        back64 = derekyu_polish_64(back64, max_colors=16, apply_selout=False)

        # Step 1b: Build a 1536x1024 4-column guide canvas with our crisp back64 in column 1 (leftmost)
        # and generate frames 2, 3, 4 of the GBA Pokeball throwing animation in columns 2, 3, 4!
        guide = Image.new("RGB", (1536, 1024), (255, 0, 255))
        cell_w = 384
        b_scaled = Image.new("RGBA", (384, 384), (255, 0, 255, 255))
        b_scaled.alpha_composite(back64.resize((384, 384), Image.NEAREST))
        guide.paste(b_scaled.convert("RGB"), (0, 320))
        guide_p = cache / "guide_astra_hero_throw4.png"
        guide.save(guide_p)

        raw_throw_p = cache / "raw_astra_hero_throw4.png"
        throw_prompt = (
            "Complete this 4-frame horizontal GBA Pokemon Emerald PLAYER BACK-SPRITE THROWING ANIMATION strip on 100% flat pure magenta #FF00FF background. "
            "There are 4 equal side-by-side columns across the wide image (all standing on the exact same bottom baseline y=704, exact same chunky 6x pixel scale and IDENTICAL 16-color palette as the sprite already in Column 1 on the far left!): "
            "COLUMN 1 (far left): Keep this EXACT ready back-view sprite unchanged. "
            "COLUMN 2 (second from left): Winding throwing arm back behind left shoulder holding the red-and-white capture orb. "
            "COLUMN 3 (third from left): Mid-throw torso leaning forward, arm whipping rapidly upward-right releasing the orb. "
            "COLUMN 4 (far right): Full dynamic follow-through back pose, throwing arm extended forward toward top-right, scarf fluttering! "
            "ALL 4 FRAMES MUST BE SEPARATE WITH CLEAN EMPTY MAGENTA GAPS BETWEEN THEM — ZERO text, ZERO boxes, ZERO grid lines, ZERO front-facing portraits. "
            f"{DEREK_YU_SPRITE_RULES}"
        )
        if force or not raw_throw_p.exists():
            raw_bytes = P._generate_with_retry("trainer-astra_hero-throw4", throw_prompt, [guide_p], "1536x1024")
            raw_throw_p.write_bytes(raw_bytes)

        full = Image.open(raw_throw_p).convert("RGB")
        fa = np.array(full).astype(int)
        border_px = np.concatenate([fa[0], fa[-1], fa[:, 0], fa[:, -1]])
        bg_med = np.median(border_px, axis=0)
        is_bg = np.sqrt(((fa - bg_med) ** 2).sum(axis=-1)) < 68
        col_ink = (~is_bg).sum(axis=0)
        cuts = [0]
        for frac in (0.25, 0.50, 0.75):
            lo, hi = int(full.width * (frac - 0.06)), int(full.width * (frac + 0.06))
            cuts.append(lo + int(np.argmin(col_ink[lo:hi])))
        cuts.append(full.width)

        frames64 = [back64]
        for idx in range(1, 4):
            sl = full.crop((cuts[idx], 0, cuts[idx + 1], full.height))
            nat_i = recover_grid_clean(sl)
            bb_i = nat_i.getbbox()
            if bb_i and (bb_i[2] - bb_i[0]) >= 18 and (bb_i[3] - bb_i[1]) >= 24:
                f64 = fit_to_64(nat_i, target_max=60, bottom_y=64)
                f64 = derekyu_polish_64(f64, max_colors=16, apply_selout=False)
                frames64.append(f64)
            else:
                frames64.append(back64.copy())
        frames64 = B.shared_palette(frames64, 16)
        frames64[0].save(hdir / "back.png", optimize=True)
        strip = Image.new("RGBA", (256, 64), (0, 0, 0, 0))
        for idx, fim in enumerate(frames64):
            strip.paste(fim, (idx * 64, 0))
        strip.save(hdir / "throw.png", optimize=True)
        _make_orb_8x8().save(hdir / "orb.png", optimize=True)
        print(f"[trainer:astra_hero  ] {time.time()-t0:5.1f}s | back span={best_span}px | saved back.png + throw.png + orb.png", flush=True)

    # 2. All 10 opponent trainers
    tids = [t for t in TRAINER_BIBLE if (not only or t in only)]

    def do_opp(tid: str):
        t0 = time.time()
        spec = TRAINER_BIBLE[tid]
        refs: list[Path] = []
        if spec["bust"]:
            bp = bust_root / spec["bust"] / "bust-base.png"
            ref_bg = Image.new("RGBA", (256, 256), (255, 0, 255, 255))
            ref_bg.alpha_composite(Image.open(bp).convert("RGBA").resize((256, 256), Image.NEAREST))
            rp = cache / f"ref_bust_{tid}.png"
            ref_bg.convert("RGB").save(rp)
            refs = [rp]
        raw_p = cache / f"raw_{tid}.png"
        best_nat: Image.Image | None = None
        best_span = 9999
        for attempt in range(3):
            extra = "" if attempt == 0 else (
                f" RETRY #{attempt}: Previous pixels were TOO FINE/SMALL! Make EVERY single pixel square 2X BIGGER (GIANT chunky 20px-wide blocks, total sprite height ONLY 54 to 60 art pixels tall — NEVER 100px tall!)"
            )
            prompt = (
                f"Create a brand-new original TRUE 64x64 GBA Pokemon Emerald battle trainer sprite: {spec['brief']} "
                "CRITICAL TRUE-64x64 LOW-RES PIXEL ART RULE: Draw on a TINY 64x64 pixel grid (ONLY 54 to 60 art pixels tall from feet to top of head — each art pixel MUST be a GIANT visible 20x20 screen-pixel square block!). "
                "DO NOT draw fine 128x128 pixel art! Classic Game Boy Advance Pokemon Ruby/Sapphire/Emerald trainer simplicity: bold clean 2x3 pixel eyes, clean flat 2-3 tone clothing blocks, crisp 1px dark indigo-plum outline (#241C34, ZERO pure #000000 black), ZERO clutter, ZERO dark sticker halo. "
                "SINGLE full-body character centered on 100% flat solid pure magenta #FF00FF background. "
                f"{DEREK_YU_SPRITE_RULES}{extra}"
            )
            if force or attempt > 0 or not raw_p.exists():
                raw_bytes = P._generate_with_retry(f"trainer64-{tid}-a{attempt}", prompt, refs, "1024x1024")
                raw_p.write_bytes(raw_bytes)
            nat = recover_grid_clean(Image.open(raw_p).convert("RGB"))
            bb = nat.getbbox()
            span = max(bb[2] - bb[0], bb[3] - bb[1]) if bb else 999
            if span < best_span:
                best_span = span
                best_nat = nat
            if 44 <= span <= 68:
                break
            print(f"[trainer:{tid:18s}] attempt {attempt} too fine (span={span}px > 68px) -> retrying chunkier!", flush=True)
        assert best_nat is not None
        sp64 = fit_to_64(best_nat, target_max=60, bottom_y=62)
        sp64 = derekyu_polish_64(sp64, max_colors=16, apply_selout=False)
        dest = out_root / tid
        dest.mkdir(parents=True, exist_ok=True)
        sp64.save(dest / "front.png", optimize=True)
        m = derekyu_metrics(sp64)
        print(f"[trainer:{tid:18s}] {time.time()-t0:5.1f}s | span={best_span}px | col={m['colors']} orph={m['orphans']}", flush=True)
        return tid, m

    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        futs = {ex.submit(do_opp, tid): tid for tid in tids}
        for fut in as_completed(futs):
            fut.result()

    # Build QA sheet (Hero 4f throw on top row + 10 opponents below in 2 rows of 5)
    qa = Image.new("RGBA", (5 * 140 + 24, 3 * 156 + 20), (24, 30, 42, 255))
    draw = ImageDraw.Draw(qa)
    draw.text((12, 8), "astra_hero (back + 4f throw)", fill=(235, 242, 255, 255))
    tp = out_root / "astra_hero" / "throw.png"
    if tp.exists():
        qa.alpha_composite(Image.open(tp).convert("RGBA").resize((512, 128), Image.NEAREST), (12, 26))
    all_opps = list(TRAINER_BIBLE.keys())
    for idx, tid in enumerate(all_opps):
        r, c = divmod(idx, 5)
        x = 12 + c * 140
        y = 166 + r * 156
        draw.text((x + 4, y), tid, fill=(235, 242, 255, 255))
        fp = out_root / tid / "front.png"
        if fp.exists():
            qa.alpha_composite(Image.open(fp).convert("RGBA").resize((128, 128), Image.NEAREST), (x + 4, y + 18))
    qa_p = cache / "trainers_qa_sheet.png"
    qa.save(qa_p)
    print(f"TRAINERS (hero + {len(tids)} opponents) DONE -> {qa_p}", flush=True)


# ─────────────────────────────────────────────────────────────────────────────
# 4. PILLAR C — Fresh 60 Original Monsters (Front + Back 64x64, ZERO Old Ref!)
# ─────────────────────────────────────────────────────────────────────────────
MONSTER_BIBLE: dict[str, str] = {
    # 1-3 Grass Starter Line (Leaf Fox / Sylvan Hare / Forest Sage)
    "leafling": "Adorable baby leaf-fox starter: cream-and-spring-green kit with two big fern-blade ears, a pink flower bud crest on forehead, fluffy curled sprout tail, bright amber eyes, playful pouncing stance.",
    "frondhare": "Agile adolescent woodland leaf-lynx/hare evolution of a leafy fox: sleek emerald fur, twin curved leaf-blade ear plumes, cream chest scarf of clover leaves, lively curled frond tail, confident athletic stance.",
    "grovewarden": "Regal final-stage Grass/Psychic forest guardian stag-fox: emerald leafy mantle draped like a sage cloak, blooming blossom crown with glowing golden pollen orbs, graceful curled fern tail, mystic poised stance.",
    # 4-6 Fire Starter Line (Ember Ram / Forge Boar-Ram / Volcano Titan)
    "sparkit": "Adorable baby ember-lamb starter: fluffy warm cream wool body, twin glowing amber-gold coiled flame horns, fiery russet hooves, bright energetic dark-orange eyes, bouncy stubby ember tail.",
    "kilnclaw": "Fierce bipedal Fire/Fighting forge-ram evolution: sturdy terracotta and cream armored fleece, blazing golden horns, glowing charcoal-ember gauntlets on fists, fierce confident martial stance.",
    "furnscale": "Mighty final-stage Fire/Fighting volcanic ram-brawler: broad crimson-obsidian lava plates, blazing golden mane & curved fire-forged horns, glowing magma gauntlets, heroic heavyweight stance.",
    # 7-9 Water Starter Line (Fin Seal-Orca / Wave Dolphin / Tide Empress)
    "aqualing": "Adorable baby wave-orca/otter starter: plump cobalt-blue body with crisp white belly patches, tall translucent sky-blue wave-crest dorsal fin, cheerful sparkling navy eyes, playful curled splash tail.",
    "brookraft": "Sleek agile Water sea-otter/dolphin evolution: streamlined cerulean body, twin swept-back aqua hydro-fins, foaming white neck crest, dynamic leaping surf stance.",
    "tidekeeper": "Majestic final-stage Water/Ice sea-serpent/leviathan guardian: deep sapphire scales, sweeping crystalline frost-foam crest along back and tail, icy pale-blue belly plates, regal coiled wave stance.",
    # 10-12 Orchard Beetle Line
    "pipbug": "Cute round acorn-grub beetle: warm moss-green carapace with tiny twin sprout antennae, bright glossy chestnut eyes, stubby cream feet, cheerful compact silhouette.",
    "podback": "Sturdy Bug/Grass seed-pod tortoise-beetle: domed layered green leaf-shell with a sprouting crimson berry bud on top, strong amber claws, resolute cute stance.",
    "orchardant": "Grand Bug/Grass orchard stag-beetle tortoise: massive mossy bark carapace sprouting twin miniature boughs bearing bright red apples, stout woody legs, proud guardian posture.",
    # 13-15 Sky Bird Line
    "gustchick": "Plump adorable sea-breeze chick: slate-blue feathered back, soft cream breast, tuft of bright sky-blue crest feathers, crisp yellow beak and feet, perky puffed-up stance.",
    "ribbonwing": "Elegant wind-swallow bird: sleek sapphire-and-cream plumage with long flowing sky-blue ribbon tail streamers curving gracefully behind, sharp bright eyes, poised perched stance.",
    "galecrest": "Heroic final-stage storm-falcon: bold cobalt and silver-white feathers, dramatic swept-back lightning-blue head crest, sweeping outstretched wind-blade wings, noble fierce gaze.",
    # 16-18 Electric Gecko / Dragon Line
    "zaptoe": "Lively baby thunder-gecko: bright golden-yellow body with dark amber zigzag stripes, glowing spark-bulb tip on curled tail, big curious eyes, nimble crouched stance.",
    "coilcrest": "Energetic Electric frilled lizard: sleek amber-and-gold scales, copper-bronze induction-coil tail stacked like a Tesla spire with a bright glowing orb tip, dynamic coiled stance.",
    "stormskink": "Fierce Electric/Dragon thunder-drake: bold canary-gold and obsidian-navy plated hide, jagged glowing amber dorsal fins crackling with voltage, muscular lizard-dragon stance.",
    # 19-21 Rock Ram / Ibex Line
    "pebblekid": "Sturdy cute granite mountain kid-goat: cream-ochre wool with chunky slate-gray stone hooves and cute curled dark-rock horns, determined lively gaze.",
    "craghoof": "Powerful Rock/Fighting crag-ibex: rugged sandstone-and-slate armored hide, sweeping dark-basalt curved horns, thick rocky forelegs braced in a charging mountain stance.",
    "ridgehorn": "Colossal Rock/Fighting granite titan-ram: towering fortress-like slate shoulder plates, immense curved obsidian horns, glowing ochre mineral seams, unstoppable stance.",
    # 22-24 Desert Scorpion Line
    "sandnip": "Cute fiery-orange desert baby scorpion: rounded amber-carapace body, stubby pincers, segmented curled tail tipped with a glowing rose-venom pearl, bright mischievous eyes.",
    "dunestalk": "Sleek Poison/Ground dune scorpion: burnished rust-and-gold segmented armor, serrated pincer claws, curving venomous rose-crystal stinger tail, predatory low stance.",
    "miragespike": "Formidable Poison/Ground mirage emperor-scorpion: regal terracotta-gold armored plates, jagged glowing rose-quartz crystal stinger blooming at tail tip, menacing poised claws.",
    # 25-27 Frost Fox / Lynx Line
    "flurrykit": "Adorable baby snow-fox/kitten: powdery ice-white fluff with pale glacier-blue ear tips and star-crystal tufts, rosy cold-cheeks, big sparkling sapphire eyes, fluffy snow-ball tail.",
    "rimepelt": "Graceful Ice/Normal arctic lynx: frost-white winter coat patterned with crisp periwinkle ice-crystal markings, tufted snowflake ears, proud poised feline stance.",
    "glaciermane": "Majestic Ice/Normal frost-lion: towering crystalline glacier-blue mane of jagged ice shards around a noble snow-white body, gleaming sapphire eyes, regal standing stance.",
    # 28-30 Lantern Moth Line
    "wickworm": "Adorable candle-caterpillar bug: plump warm-gold segmented body with amber stripes and a tiny bright orange-yellow candle flame burning atop its head stem, sweet beaming face.",
    "lanternwing": "Charming Bug/Fire ember-moth: fuzzy golden body with twin rounded wings glowing like stained-glass flame lanterns, feathery dark-amber antennae, hovering cute pose.",
    "beaconmoth": "Radiant Bug/Fire solar-seraph moth: grand symmetrical crimson-and-gold wings etched with blazing sun-flame patterns, warm fluffy golden thorax, majestic hovering wingspan.",
    # 31-33 Venom Newt / Frill-Lizard Line
    "miretail": "Playful swamp poison-tadpole/newt: glossy violet-indigo smooth skin with bright coral-pink cheek gills and a curling bubbling fin tail, cheeky yellow eyes.",
    "venomfrill": "Stylish Poison/Water frill-necked salamander: sleek indigo-purple body with a dramatic fanned coral-orange pleated neck frill, agile crouched stance.",
    "marshcrown": "Regal Poison/Water swamp basilisk-lord: upright dark-amethyst scaled predator wearing a towering radiant coral-pink crown frill, sweeping finned tail, intimidating proud pose.",
    # 34-36 Bramble Boar Line
    "rootpig": "Cute plump truffle-boar piglet: earthy chestnut hide, tiny ivory tusks, dark muddy snout, little green sprout growing from its back, energetic trotting stance.",
    "brambleboar": "Tough Ground/Grass thorn-boar: rugged brown bark-like fur tangled with lush green bramble vines and ruby berries across its back, curved ivory tusks, feisty charging stance.",
    "briartusk": "Massive Ground/Grass ancient forest mammoth-boar: mighty oak-bark shoulders draped in thick leafy vines, grand curving root-tusks, heavy unstoppable earth-shaker pose.",
    # 37-39 Dream Mantis Line
    "dozemite": "Cute sleepy psychic-moth/mantis nymph: soft lavender-and-cream rounded body, crescent-shaped head feelers, dreamy half-closed glowing magenta eyes, floating serene stance.",
    "trancescythe": "Elegant Psychic/Bug crescent mantis: slender violet-and-mint segmented body, luminous curved jade-and-lavender energy scythe blades, mystical poised stance.",
    "oraclemantis": "Enlightened Psychic/Bug oracle-mantis: ornate royal-amethyst carapace, floating translucent pearl-cyan wings, twin glowing emerald crescent scythes, regal floating stance.",
    # 40-42 Mole / Digger Line
    "gritnose": "Cute round star-nosed baby mole: warm taupe-brown fur, oversized bubblegum-pink star snout, chunky cream digging claws, cheerful squinting eyes.",
    "tunnelpaw": "Sturdy Ground tunnel-mole: burly chocolate-brown body with rugged stone-gray helmet ridge on head, huge triple-bladed excavation claws, ready-to-dig squat stance.",
    "faultdigger": "Mighty Ground/Rock tectonic drill-mole: heavy armored granite shoulder plates, huge metallic-slate claw gauntlets, vivid pink drill-snout, earth-splitting hero pose.",
    # 43-45 Puppet Ghost Line
    "threadimp": "Cute mischievous patchwork-doll ghost monster with solid opaque silhouette (ZERO aura, ZERO mist, ZERO outer glow!): indigo hooded cloak with crisp purple stitches, bright yellow button eyes, dangling stitched sleeve ribbons, playful grin.",
    "hushdoll": "Eerie-charming Ghost lantern-doll: draped midnight-blue tattered robes, glowing golden-orange soul heart pulsing at chest, floating expressive hood-silhouette.",
    "veilmaster": "Regal Ghost/Psychic phantom-puppeteer: wide glowing amber-orange witch-shroud hat with mystical eye emblem, swirling indigo shadow cloak, commanding spectral levitation.",
    # 46-48 Coastal Heron Line
    "reedpeep": "Cute tiny marsh sandpiper chick: bright teal-aqua plump feathers, long sunny-yellow beak, thin dark reed-legs, curious bobbing coastal stance.",
    "fenstrider": "Graceful Flying/Water coastal egret: tall slender slate-teal heron with swept crown plume, crisp cream belly, poised on long slender legs.",
    "mistralheron": "Majestic Flying/Water tempest heron: sweeping seafoam-and-azure wing plumes, flowing white crest feathers whipping in the gale, noble tall coastal guardian stance.",
    # 49-51 Coral Crab Line
    "coralpin": "Cute lively reef hermit-crab: bright coral-pink shell and legs, one oversized vibrant turquoise-crystal pincer claw, eager sparkling dark eyes.",
    "reefguard": "Sturdy Water/Rock reef-shield crab: armored coral-red crab carrying a gleaming turquoise sea-crystal boulder carapace, heavy twin aquamarine shield claws.",
    "atollclamp": "Colossal Water/Rock coral-fortress king crab: towering living-reef crown dome glowing with cyan tide-pools, massive turquoise crusher claws, imposing royal crab stance.",
    # 52-54 Sea Dragon Line
    "curlfin": "Charming baby sea-dragon/seahorse: turquoise-and-gold curled tail, delicate fluttering coral-amber fin wings, bright intelligent dragon eyes, buoyant floating pose.",
    "brinewyrm": "Sleek Dragon/Water coastal wyvern-drake: shimmering azure-teal scales, fanned golden-trimmed fin wings, pearl-white crest mane, graceful S-curved serpentine dragon stance.",
    "abyssail": "Legendary-looking Dragon/Water ocean-sail dragon: sweeping translucent turquoise sail-wings studded with amber gems, long sinuous sea-serpent body, majestic roaring pose.",
    # 55-60 Rare / Mythic Standalone Aces
    "thundercairn": "Noble Electric/Rock lightning-kirin hound: golden-ochre armored stone-plates strapped over an agile thunder-beast, crackling cobalt-blue plasma mane and tail, heroic stance.",
    "winterquill": "Ethereal Ice/Flying snow-seraph owl-swan: pure gleaming frost-white plumage with iridescent violet-blue wingtips, dainty crown crest, graceful mid-air spread wings.",
    "solmane": "Proud Fire/Normal sun-lion cub-prince: warm golden-amber coat, blazing sculpted sun-ray mane of crimson and gold, glowing flame-tuft tail, regal sitting-ready lion stance.",
    "lunavane": "Mystic Psychic/Water moon-manta ray: graceful periwinkle-violet manta body with glowing crescent-moon markings and cyan star-jewel forehead crest, gliding serenely.",
    "relicarab": "Ancient Bug/Rock golden-scarab beetle-steed: ornate bronze-and-ochre temple-carved carapace, glowing emerald crystal wings, golden pharaoh-horn crest, dignified stance.",
    "astralhart": "Noble forest stag monster with crisp solid opaque silhouette (ZERO outer glow, ZERO aura, ZERO haze!): slender sage-green and cream deer body with solid branching crystal-teal antlers holding crisp tiny golden star gems, serene noble stance.",
}


def load_monster_catalog() -> tuple[list[dict[str, Any]], set[str]]:
    play_json = ROOT / "dist/demos/emerald-crown.play.json"
    d = json.loads(play_json.read_text(encoding="utf-8"))
    species = d["database"].get("monsterSpecies", [])
    troops = d["database"].get("troops", [])
    enemies_by_id = {e["id"]: e for e in d["database"].get("enemies", [])}

    active_ids: set[str] = {
        "mx_species_spriglet", "mx_species_coalbit", "mx_species_rivulet",
        "mx_species_frondhare", "mx_species_kilnclaw", "mx_species_brookraft",
        "mx_species_astralhart",
    }
    for t in troops:
        for m in t.get("members", []):
            en = enemies_by_id.get(m["enemyId"])
            if en and en.get("speciesId"):
                active_ids.add(en["speciesId"])

    items, seen, active_slugs = [], set(), set()
    for s in species:
        fr = s["graphic"].get("monsterResourceId") or ""
        if not (fr.startswith("harness-monster-") and fr.endswith("-front")):
            continue
        slug = fr[len("harness-monster-"):-len("-front")]
        if s["id"] in active_ids:
            active_slugs.add(slug)
        if slug in seen:
            continue
        seen.add(slug)
        items.append({"slug": slug, "id": s["id"], "name": s["name"], "types": s.get("types", [])})
    return items, active_slugs


TRUE_64_MONSTER_RULES = (
    "CRITICAL TRUE 64x64 LOW-RES GBA PIXEL ART RULE (ZERO MUSH, ZERO SPECKLES, ZERO BROKEN LINES): "
    "You MUST draw on a TINY 64x64 pixel grid (ONLY 44 to 58 art pixels wide/tall — each art pixel MUST be a GIANT visible 20x20-screen-pixel solid square block!). "
    "DO NOT draw fine 128x128 pixel art! Think authentic Game Boy Advance Pokemon Emerald / FireRed / Ruby / Sapphire 64x64 battle sprites: "
    "1) LARGE CLEAN FLAT COLOR CLUSTERS (2 to 3 crisp shading tones per body surface sculpted from top-left light — ZERO noisy dithering, ZERO tiny 1px speckles, ZERO muddy gradients!). "
    "2) BOLD EXPRESSIVE ANIME-CREATURE FACE: Crisp readable 3x4 or 4x5 art-pixel eyes with a clean 1px white specular highlight dot, simple charming mouth, instantly recognizable silhouette. "
    "3) CRISP CONTINUOUS 1px OUTER OUTLINE (rich deep indigo-plum #241C34 or deep tinted shadow ink, ZERO pure #000000 black) touching the flat #FF00FF magenta background directly on EVERY side! "
    "4) STRICTLY FORBIDDEN: ZERO dark sticker border, ZERO thick dark aura/halo/glow, ZERO drop shadow, ZERO pedestal, ZERO text, ZERO frame! "
    "5) STRICT 14-to-16 COLOR PALETTE, ZERO anti-aliasing, ZERO blur."
)


def run_monsters(tier: str = "active", concurrency: int = 5, force: bool = False, only: list[str] | None = None) -> None:
    items, active_slugs = load_monster_catalog()
    if only:
        wanted = set(only)
        batch = [it for it in items if it["slug"] in wanted]
    elif tier == "active":
        batch = [it for it in items if it["slug"] in active_slugs]
    elif tier == "dex":
        batch = [it for it in items if it["slug"] not in active_slugs]
    else:
        batch = items

    cache = CACHE_DIR / "monsters_v2_1to1"
    cache.mkdir(parents=True, exist_ok=True)
    out_root = ROOT / "public/assets/harnesses/monster-collect-species"

    def do_one(it: dict[str, Any]):
        slug = it["slug"]
        t0 = time.time()
        types_str = "/".join(it["types"]) or "monster"
        design = MONSTER_BIBLE.get(slug, f"Original charming {types_str}-type RPG monster '{it['name']}' ({slug}).")

        # Stage 1: Standalone TRUE 1:1 64x64 FRONT sprite (1024x1024, ZERO old ref, auto-gated <= 64px!)
        raw_fr = cache / f"raw_{slug}_front.png"
        best_fr_nat: Image.Image | None = None
        best_fr_span = 9999
        for attempt in range(3):
            extra = "" if attempt == 0 else (
                f" RETRY #{attempt}: Previous attempt had pixels TOO FINE/SMALL! MAKE EVERY SINGLE PIXEL SQUARE 2X BIGGER AND CHUNKIER (ONLY 44 to 58 art pixels wide/tall across the entire canvas)!"
            )
            fr_prompt = (
                f"Create a 100% BRAND-NEW original TRUE 64x64 GBA Pokemon Emerald FRONT battle sprite of a {types_str}-type monster: {design} "
                "POSE: Dynamic, charming iconic 3/4 FRONT battle pose facing FRONT-LEFT, centered on 100% flat uniform solid pure magenta #FF00FF background with comfortable empty magenta margin around all sides. "
                f"{TRUE_64_MONSTER_RULES}{extra}"
            )
            if force or attempt > 0 or not raw_fr.exists():
                raw_fr.write_bytes(P._generate_with_retry(f"mon64-fr-{slug}-a{attempt}", fr_prompt, [], "1024x1024"))
            nat = recover_grid_clean(Image.open(raw_fr).convert("RGB"))
            bb = nat.getbbox()
            span = max(bb[2] - bb[0], bb[3] - bb[1]) if bb else 999
            if span < best_fr_span:
                best_fr_span = span
                best_fr_nat = nat
            if 36 <= span <= 64:
                break
            print(f"[mon-fr:{slug:14s}] attempt {attempt} too fine (span={span}px > 64px) -> retrying chunkier!", flush=True)

        assert best_fr_nat is not None
        # Exact 1:1 copy if <= 58px, gentle fit if 59..64px!
        fr64 = fit_to_64(best_fr_nat, target_max=58, bottom_y=60)
        fr64 = derekyu_polish_64(fr64, max_colors=16, apply_selout=False)

        # Stage 2: Standalone TRUE 1:1 64x64 BACK sprite referencing ONLY our brand-new 1:1 front sprite!
        ref_bg = Image.new("RGBA", (64, 64), (255, 0, 255, 255))
        ref_bg.alpha_composite(fr64)
        ref_fr_p = cache / f"ref_fr_{slug}.png"
        ref_bg.convert("RGB").resize((512, 512), Image.NEAREST).save(ref_fr_p)

        raw_bk = cache / f"raw_{slug}_back.png"
        best_bk_nat: Image.Image | None = None
        best_bk_span = 9999
        for attempt in range(3):
            extra = "" if attempt == 0 else (
                f" RETRY #{attempt}: Previous pixels were TOO FINE! Match the EXACT GIANT CHUNKY pixel square size of the reference image (44 to 58 art pixels max)!"
            )
            bk_prompt = (
                f"Create the matching TRUE 64x64 GBA Pokemon Emerald BACK battle sprite for THIS EXACT monster shown in the reference image ({design}). "
                "VIEW: Classic Pokemon Emerald 3/4 BACK view seen from BEHIND-LEFT looking away toward TOP-RIGHT (we see its back, tail, ears/horns/wings from behind, NOT its front face!). "
                "CRITICAL MATCH: Use the EXACT SAME giant chunky pixel square size, EXACT SAME proportions, and IDENTICAL 16-color palette as the reference sprite! "
                "SINGLE sprite centered on 100% flat uniform solid pure magenta #FF00FF background. "
                f"{TRUE_64_MONSTER_RULES}{extra}"
            )
            if force or attempt > 0 or not raw_bk.exists():
                raw_bk.write_bytes(P._generate_with_retry(f"mon64-bk-{slug}-a{attempt}", bk_prompt, [ref_fr_p], "1024x1024"))
            nat = recover_grid_clean(Image.open(raw_bk).convert("RGB"))
            bb = nat.getbbox()
            span = max(bb[2] - bb[0], bb[3] - bb[1]) if bb else 999
            if span < best_bk_span:
                best_bk_span = span
                best_bk_nat = nat
            if 36 <= span <= 64:
                break
            print(f"[mon-bk:{slug:14s}] attempt {attempt} too fine (span={span}px > 64px) -> retrying chunkier!", flush=True)

        assert best_bk_nat is not None
        bk64 = fit_to_64(best_bk_nat, target_max=58, bottom_y=62)
        bk64 = derekyu_polish_64(bk64, max_colors=16, apply_selout=False)
        fr_pol, bk_pol = B.shared_palette([fr64, bk64], 16)

        dest_dir = out_root / slug
        dest_dir.mkdir(parents=True, exist_ok=True)
        fr_pol.save(dest_dir / "front.png", optimize=True)
        bk_pol.save(dest_dir / "back.png", optimize=True)

        mf, mb = derekyu_metrics(fr_pol), derekyu_metrics(bk_pol)
        print(f"[mon:{slug:14s}] {time.time()-t0:5.1f}s | span={best_fr_span}/{best_bk_span}px | orph={mf['orphans']}/{mb['orphans']}", flush=True)
        return slug, mf, mb

    report = {}
    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        futs = {ex.submit(do_one, it): it["slug"] for it in batch}
        for fut in as_completed(futs):
            slug = futs[fut]
            try:
                _, mf, mb = fut.result()
                report[slug] = {"front": mf, "back": mb}
            except Exception as e:
                print(f"[mon:{slug}] ERROR: {e}", flush=True)
                report[slug] = {"error": str(e)}

    cols, pw, ph = 4, 276, 156
    rows = (len(batch) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * pw + 16, rows * ph + 20), (24, 30, 42, 255))
    draw = ImageDraw.Draw(sheet)
    for i, it in enumerate(batch):
        slug = it["slug"]
        r, c = divmod(i, cols)
        x0, y0 = 8 + c * pw, 10 + r * ph
        draw.text((x0 + 4, y0), f"{slug}", fill=(235, 242, 255, 255))
        fp, bp = out_root / slug / "front.png", out_root / slug / "back.png"
        if fp.exists():
            sheet.alpha_composite(Image.open(fp).convert("RGBA").resize((128, 128), Image.NEAREST), (x0 + 4, y0 + 20))
        if bp.exists():
            sheet.alpha_composite(Image.open(bp).convert("RGBA").resize((128, 128), Image.NEAREST), (x0 + 140, y0 + 20))
    sheet_p = cache / f"monsters_{tier}_qa_sheet.png"
    sheet.save(sheet_p)
    (cache / f"monsters_{tier}_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"MONSTERS ({tier}, {len(batch)}) DONE -> {sheet_p}", flush=True)


# ─────────────────────────────────────────────────────────────────────────────
# 5. PILLAR D — Fresh Title, Intro Meadow, 6 Illustrated Opening Scenes & 8 Battle BGs
# ─────────────────────────────────────────────────────────────────────────────
def _quantize_scene_pixelart(raw: Image.Image, target_w: int, target_h: int, max_colors: int = 48, upscale_to: tuple[int, int] | None = None) -> Image.Image:
    """Convert generated GBA illustration into crisp native pixel art (target_w x target_h) with clean GBA palette."""
    im = raw.convert("RGB")
    # Crop to exact target aspect ratio centered
    src_ar = im.width / im.height
    dst_ar = target_w / target_h
    if src_ar > dst_ar:
        nw = round(im.height * dst_ar)
        x0 = (im.width - nw) // 2
        im = im.crop((x0, 0, x0 + nw, im.height))
    else:
        nh = round(im.width / dst_ar)
        y0 = (im.height - nh) // 2
        im = im.crop((0, y0, im.width, y0 + nh))
    # Box-downsample to crisp native GBA grid, then quantize cleanly with NO muddy noise
    nat = im.resize((target_w, target_h), Image.Resampling.BOX)
    q = nat.quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    if upscale_to:
        q = q.resize(upscale_to, Image.NEAREST)
    return q


def run_scenes(concurrency: int = 4, force: bool = False, only: list[str] | None = None) -> None:
    cache = CACHE_DIR / "scenes"
    cache.mkdir(parents=True, exist_ok=True)
    astra_dir = ROOT / "public/assets/emerald-monster/astra"
    open_dir = astra_dir / "opening"
    battle_dir = ROOT / "public/assets/emerald-monster/battle"
    open_dir.mkdir(parents=True, exist_ok=True)
    battle_dir.mkdir(parents=True, exist_ok=True)

    # Optional fresh-only references to our newly drawn Starters + Hero for Title Art!
    mon_root = ROOT / "public/assets/harnesses/monster-collect-species"
    starter_refs: list[Path] = []
    if all((mon_root / s / "front.png").exists() for s in ("leafling", "sparkit", "aqualing")):
        sstrip = Image.new("RGB", (640, 224), (255, 0, 255))
        for idx, s in enumerate(("leafling", "sparkit", "aqualing")):
            bg = Image.new("RGBA", (192, 192), (255, 0, 255, 255))
            bg.alpha_composite(Image.open(mon_root / s / "front.png").convert("RGBA").resize((192, 192), Image.NEAREST))
            sstrip.paste(bg.convert("RGB"), (16 + idx * 208, 16))
        sp = cache / "ref_new_starters.png"
        sstrip.save(sp)
        starter_refs = [sp]

    jobs: list[dict[str, Any]] = [
        # Title Art (240x160 native -> 480x320 exact 2x)
        {
            "id": "title_day",
            "out": astra_dir / "title-day.png",
            "w": 240, "h": 160, "colors": 56, "upscale": (480, 320), "refs": starter_refs,
            "prompt": (
                "Breathtaking GBA Pokemon Emerald / Golden Sun pixel-art TITLE SCREEN landscape (3:2 wide, NO TEXT, NO LOGO). "
                "Upper half: radiant cobalt-to-azure sunlit coastal sky with fluffy sculpted cumulus clouds and generous clear blue sky space in the upper-left for a game logo. "
                "Midground: sparkling turquoise archipelago bay with sunlit harbor town, white lighthouse, and emerald green coastal mountains on the horizon. "
                "Lower-right foreground: grassy wildflower cliff overlooking the sea where a young trainer boy in a blue star-cap stands from behind gazing toward the horizon alongside three adorable starter monsters (a green leaf-fox, a fluffy golden-horned flame lamb, and a blue wave-fin orca matching the reference sheet!). "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        # Title Intro Meadow (240x160 native -> 240x160)
        {
            "id": "intro_meadow",
            "out": astra_dir / "intro-meadow.png",
            "w": 240, "h": 160, "colors": 48, "upscale": None, "refs": [],
            "prompt": (
                "Vibrant GBA Pokemon Emerald sunlit hillside meadow backdrop (3:2 wide, NO characters, NO monsters, NO text). "
                "Bright azure sky with crisp white summer clouds, distant turquoise sea bay and lush green islands on the horizon, "
                "rolling emerald grass hill in the lower third dotted with tiny yellow and white wildflowers and a clean dirt trail across the bottom for running sprites. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        # 6 Brand-New Illustrated Opening Cutscenes (240x160 native -> 480x320 exact 2x)
        {
            "id": "op_01_dawn",
            "out": open_dir / "01_dawn.png",
            "w": 240, "h": 160, "colors": 48, "upscale": (480, 320), "refs": [],
            "prompt": (
                "GBA pixel-art opening cutscene illustration: Golden sunrise over the Astra Archipelago islands (NO text, NO UI). "
                "Warm apricot-and-cerulean dawn sky with glittering rays, sparkling turquoise ocean waves, scenic harbor cliffs with a red-roofed seaside village and glowing white lighthouse, flocks of tiny white sea-birds soaring in the distance. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        {
            "id": "op_02_welcome",
            "out": open_dir / "02_welcome.png",
            "w": 240, "h": 160, "colors": 48, "upscale": (480, 320), "refs": [],
            "prompt": (
                "GBA pixel-art opening cutscene illustration: Bright sunlit coastal monster research laboratory interior (NO text, NO UI, NO characters in center so a character sprite can stand front-center). "
                "Large panoramic arched windows overlooking the sunny blue ocean, wooden bookshelves, star-compass astrolabe, botanical terrariums, warm checkered stone-and-wood floor, airy welcoming atmosphere. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        {
            "id": "op_03_capsule",
            "out": open_dir / "03_capsule.png",
            "w": 240, "h": 160, "colors": 48, "upscale": (480, 320), "refs": [],
            "prompt": (
                "GBA pixel-art opening cutscene illustration: Sunlit coastal research terrace overlooking the emerald bay (NO text, NO UI, NO characters). "
                "Clean warm sandstone courtyard with blooming garden planter beds along the edges, bright sunlit blue sky and distant lighthouse, spacious open foreground stage ready for a monster capsule reveal. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        {
            "id": "op_04_stage",
            "out": open_dir / "04_stage.png",
            "w": 240, "h": 160, "colors": 48, "upscale": (480, 320), "refs": [],
            "prompt": (
                "GBA pixel-art opening cutscene illustration: Magical sun-dappled botanical garden sanctuary pedestal (NO text, NO UI, NO monsters so 3 starter sprites can leap onto the stage). "
                "Lush arching emerald flower trellis, warm dappled sunlight rays slanting from top-left, soft misty turquoise backdrop, clean mossy-stone terrace across lower half. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        {
            "id": "op_05_gym",
            "out": open_dir / "05_gym.png",
            "w": 240, "h": 160, "colors": 48, "upscale": (480, 320), "refs": [],
            "prompt": (
                "GBA pixel-art opening cutscene illustration: Grand Solbaram Botanical Gym arena interior (NO text, NO UI, NO characters). "
                "Soaring timber-and-glass greenhouse roof with sunbeams pouring onto a crisp painted grass-and-wood battle court, hanging ivy banners, blooming leaf-emblem crest on far wall. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        {
            "id": "op_06_town",
            "out": open_dir / "06_town.png",
            "w": 240, "h": 160, "colors": 48, "upscale": (480, 320), "refs": [],
            "prompt": (
                "GBA pixel-art opening cutscene illustration: Cheerful morning view of Mulgyeol Harbor coastal hometown (NO text, NO UI, NO characters). "
                "Cozy red-roofed cottages nestled beside a winding sunlit cobble path, gentle turquoise bay with sailboats, swaying coastal pines, warm breezy morning light. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        # 8 Unified GBA Battle Backdrops (240x120 native!)
        {
            "id": "battle_grass",
            "out": battle_dir / "grass.png",
            "w": 240, "h": 120, "colors": 36, "upscale": None, "refs": [],
            "prompt": (
                "GBA Pokemon Emerald side-view BATTLE BACKGROUND (2:1 wide, NO characters, NO monsters, NO UI, NO ground circles/pads). "
                "Soft sunlit coastal meadow: bright airy pastel-sky upper half with gentle distant sea hills and swaying sunlit grass blades along the mid-horizon, clean calm light-green meadow ground in lower half so foreground 64x64 battle sprites stand out with crystal clarity. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        {
            "id": "battle_forest",
            "out": battle_dir / "forest.png",
            "w": 240, "h": 120, "colors": 36, "upscale": None, "refs": [],
            "prompt": (
                "GBA Pokemon Emerald side-view BATTLE BACKGROUND (2:1 wide, NO characters, NO monsters, NO UI, NO ground circles/pads). "
                "Sun-dappled emerald pine woodland clearing: soft misty teal-green tree trunks and sunlit leaf canopy with golden sunbeams in background, calm mossy forest floor in lower half so foreground sprites pop cleanly. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        {
            "id": "battle_beach",
            "out": battle_dir / "sand.png",
            "w": 240, "h": 120, "colors": 36, "upscale": None, "refs": [],
            "prompt": (
                "GBA Pokemon Emerald side-view BATTLE BACKGROUND (2:1 wide, NO characters, NO monsters, NO UI, NO ground circles/pads). "
                "Sunny tropical coastal beach: brilliant blue sky with soft white cumulus clouds, sparkling turquoise ocean horizon with gentle foam, smooth warm cream-gold sand shore across lower half. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        {
            "id": "battle_water",
            "out": battle_dir / "water.png",
            "w": 240, "h": 120, "colors": 36, "upscale": None, "refs": [],
            "prompt": (
                "GBA Pokemon Emerald side-view BATTLE BACKGROUND (2:1 wide, NO characters, NO monsters, NO UI, NO ground circles/pads). "
                "Open sunlit coastal bay: clear cerulean sky with distant rocky islets, calm shimmering azure sea surface across lower half with crisp horizontal pixel light ripples. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        {
            "id": "battle_cave",
            "out": battle_dir / "cave.png",
            "w": 240, "h": 120, "colors": 36, "upscale": None, "refs": [],
            "prompt": (
                "GBA Pokemon Emerald side-view BATTLE BACKGROUND (2:1 wide, NO characters, NO monsters, NO UI, NO ground circles/pads). "
                "Atmospheric coastal sea-cavern: cool slate-indigo rock arches with softly glowing seafoam-aqua crystal veins and a glimmering coastal grotto opening, clean slate stone cavern floor in lower half. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        {
            "id": "battle_shrine",
            "out": battle_dir / "shrine.png",
            "w": 240, "h": 120, "colors": 36, "upscale": None, "refs": [],
            "prompt": (
                "GBA Pokemon Emerald side-view BATTLE BACKGROUND (2:1 wide, NO characters, NO monsters, NO UI, NO ground circles/pads). "
                "Ancient Sky-Cape Starlight Shrine: grand weathered ivory stone pillars overlooking a twilight-indigo and golden-horizon sea of clouds, luminous celestial sky, clean pale stone sanctuary floor in lower half. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        {
            "id": "battle_snow",
            "out": battle_dir / "snow.png",
            "w": 240, "h": 120, "colors": 36, "upscale": None, "refs": [],
            "prompt": (
                "GBA Pokemon Emerald side-view BATTLE BACKGROUND (2:1 wide, NO characters, NO monsters, NO UI, NO ground circles/pads). "
                "Crisp alpine snowfield: pale winter-azure sky, distant frosted indigo peaks and snow-dusted pines, clean bright snowdrift plain in lower half. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
        {
            "id": "battle_indoor",
            "out": battle_dir / "indoor.png",
            "w": 240, "h": 120, "colors": 36, "upscale": None, "refs": [],
            "prompt": (
                "GBA Pokemon Emerald side-view BATTLE BACKGROUND (2:1 wide, NO characters, NO monsters, NO UI, NO ground circles/pads). "
                "Bright coastal Pokemon Gym / Lab arena interior: airy glass-and-timber hall walls with soft sunlight panels in background, clean polished light-slate & warm-wood court floor in lower half. "
                f"{DEREK_YU_SCENE_RULES}"
            ),
        },
    ]

    if only:
        wanted = set(only)
        jobs = [j for j in jobs if j["id"] in wanted]

    def do_scene(job: dict[str, Any]):
        t0 = time.time()
        jid = job["id"]
        raw_p = cache / f"raw_{jid}.png"
        if force or not raw_p.exists():
            raw_bytes = P._generate_with_retry(f"scene-{jid}", job["prompt"], job["refs"], "1536x1024")
            raw_p.write_bytes(raw_bytes)
        out_im = _quantize_scene_pixelart(
            Image.open(raw_p),
            job["w"],
            job["h"],
            max_colors=job["colors"],
            upscale_to=job["upscale"],
        )
        out_p: Path = job["out"]
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_im.save(out_p, optimize=True)
        print(f"[scene:{jid:14s}] {time.time()-t0:5.1f}s | saved {out_im.size} -> {out_p.relative_to(ROOT)}", flush=True)
        return jid

    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        futs = {ex.submit(do_scene, j): j["id"] for j in jobs}
        for fut in as_completed(futs):
            fut.result()

    # Build scenes QA contact sheet
    cols = 4
    rows = (len(jobs) + cols - 1) // cols
    tw, th = 240, 160
    qa = Image.new("RGB", (cols * (tw + 12) + 12, rows * (th + 28) + 16), (24, 30, 42))
    draw = ImageDraw.Draw(qa)
    for i, j in enumerate(jobs):
        r, c = divmod(i, cols)
        x, y = 12 + c * (tw + 12), 12 + r * (th + 28)
        draw.text((x + 2, y), j["id"], fill=(235, 242, 255))
        im = Image.open(j["out"]).convert("RGB")
        im = im.resize((tw, round(tw * im.height / im.width)), Image.NEAREST)
        qa.paste(im, (x, y + 18))
    qa_p = cache / "scenes_qa_sheet.png"
    qa.save(qa_p)
    print(f"SCENES ({len(jobs)}) DONE -> {qa_p}", flush=True)


# ─────────────────────────────────────────────────────────────────────────────
# 6. 4-Frame GBA Integer-Pixel Idle Strip Baker (256x64 RGBA)
# ─────────────────────────────────────────────────────────────────────────────
IDLE_PLAN = ((0, 0, 0), (1, -1, 1), (1, 0, 0), (0, 1, -1))
LEG_SHARE, TAIL_SHARE, TAIL_ROOT_SHARE = 0.42, 0.28, 0.15


def _shift_band(arr: np.ndarray, x0: int, x1: int, y_top: int, y_cut: int, dy: int) -> np.ndarray:
    h, w = arr.shape[:2]
    out = arr.copy()
    top, cut = max(0, y_top), min(h - 1, y_cut)
    xs0, xs1 = max(0, x0), min(w, x1)
    if xs0 >= xs1 or top > cut:
        return out
    for x in range(xs0, xs1):
        out[top:cut + 1, x] = (0, 0, 0, 0)
        for y in range(top, cut + 1):
            ny = y + dy
            if top <= ny <= cut and arr[y, x, 3] > 0:
                out[ny, x] = arr[y, x]
        if arr[cut, x, 3] > 0 and out[cut, x, 3] == 0:
            out[cut, x] = arr[cut, x]
    return out


def _flame_box(arr: np.ndarray) -> tuple[int, int, int, int] | None:
    h, w = arr.shape[:2]
    alpha = arr[..., 3] > 0
    rgb = arr[..., :3].astype(np.float32)
    warm = alpha & (rgb[..., 0] >= 215) & (rgb[..., 1] >= 120) & (rgb[..., 0] - rgb[..., 2] >= 65)
    if int(warm.sum()) < 6:
        return None
    visited = np.zeros((h, w), dtype=bool)
    best: list[tuple[int, int]] = []
    for y in range(h):
        for x in range(w):
            if not warm[y, x] or visited[y, x]:
                continue
            comp, stack = [], [(y, x)]
            visited[y, x] = True
            while stack:
                cy, cx = stack.pop()
                comp.append((cy, cx))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and warm[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            stack.append((ny, nx))
            if len(comp) > len(best):
                best = comp
    if len(best) < 6:
        return None
    ys, xs = [p[0] for p in best], [p[1] for p in best]
    return (min(xs) - 2, min(ys) - 2, max(xs) + 2, max(ys) + 2)


def bake_idle_strip_64(img: Image.Image, side: str, is_fire: bool = False) -> Image.Image:
    arr = np.array(img.convert("RGBA"))
    h, w = arr.shape[:2]
    ys, xs = np.where(arr[..., 3] > 0)
    strip = Image.new("RGBA", (w * 4, h), (0, 0, 0, 0))
    if len(xs) == 0:
        return strip
    left, right = int(xs.min()), int(xs.max()) + 1
    top, bottom = int(ys.min()), int(ys.max())
    bh, bw = bottom - top + 1, right - left
    cut = bottom - round(bh * LEG_SHARE)
    tail_w = round(bw * TAIL_SHARE)
    tx0, tx1 = (right - tail_w, right) if side == "front" else (left, left + tail_w)
    tail_cut = bottom - round(bh * TAIL_ROOT_SHARE)
    flame = _flame_box(arr) if is_fire else None
    for idx, (breathe, tail, flicker) in enumerate(IDLE_PLAN):
        frame = arr.copy()
        if breathe:
            frame = _shift_band(frame, left, right, top, cut, breathe)
        if tail:
            frame = _shift_band(frame, tx0, tx1, top - 1, tail_cut, tail)
        if flame and flicker:
            fx0, fy0, fx1, fy1 = flame
            mid = (fx0 + fx1) // 2
            hx0, hx1 = (fx0, mid) if flicker > 0 else (mid, fx1 + 1)
            frame = _shift_band(frame, hx0, hx1, fy0, min(fy1, bottom - 1), -1)
        strip.paste(Image.fromarray(frame, "RGBA"), (idx * w, 0))
    return strip


def run_bake_idle(only: list[str] | None = None) -> None:
    items, _ = load_monster_catalog()
    types_by_slug = {it["slug"]: set(it["types"]) for it in items}
    out_root = ROOT / "public/assets/harnesses/monster-collect-species"
    slugs = only if only else sorted(p.name for p in out_root.iterdir() if p.is_dir() and (p / "front.png").exists())
    count = 0
    for slug in slugs:
        d = out_root / slug
        is_fire = "fire" in types_by_slug.get(slug, set())
        anim_dir = d / "anim"
        anim_dir.mkdir(parents=True, exist_ok=True)
        for side in ("front", "back"):
            src = d / f"{side}.png"
            if src.exists():
                bake_idle_strip_64(Image.open(src), side, is_fire=is_fire).save(anim_dir / f"{side}-idle.png", optimize=True)
                count += 1
    print(f"BAKED {count} idle strips ({len(slugs)} species)", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_bu = sub.add_parser("busts")
    p_bu.add_argument("--concurrency", type=int, default=4)
    p_bu.add_argument("--force", action="store_true")
    p_bu.add_argument("--only", nargs="*")

    p_tr = sub.add_parser("trainers")
    p_tr.add_argument("--concurrency", type=int, default=4)
    p_tr.add_argument("--force", action="store_true")
    p_tr.add_argument("--only", nargs="*")

    p_mo = sub.add_parser("monsters")
    p_mo.add_argument("--tier", choices=["active", "dex", "all"], default="active")
    p_mo.add_argument("--concurrency", type=int, default=5)
    p_mo.add_argument("--force", action="store_true")
    p_mo.add_argument("--only", nargs="*")

    p_sc = sub.add_parser("scenes")
    p_sc.add_argument("--concurrency", type=int, default=4)
    p_sc.add_argument("--force", action="store_true")
    p_sc.add_argument("--only", nargs="*")

    p_bi = sub.add_parser("bake-idle")
    p_bi.add_argument("--only", nargs="*")

    p_li = sub.add_parser("lint")
    p_li.add_argument("target")

    args = ap.parse_args()
    if args.cmd == "busts":
        run_busts(concurrency=args.concurrency, force=args.force, only=args.only)
    elif args.cmd == "trainers":
        run_trainers(concurrency=args.concurrency, force=args.force, only=args.only)
    elif args.cmd == "monsters":
        run_monsters(tier=args.tier, concurrency=args.concurrency, force=args.force, only=args.only)
    elif args.cmd == "scenes":
        run_scenes(concurrency=args.concurrency, force=args.force, only=args.only)
    elif args.cmd == "bake-idle":
        run_bake_idle(only=args.only)
    elif args.cmd == "lint":
        tp = Path(args.target)
        files = sorted(tp.rglob("*.png")) if tp.is_dir() else [tp]
        for f in files:
            print(f"{f}: {derekyu_metrics(Image.open(f))}")


if __name__ == "__main__":
    main()
