#!/usr/bin/env python3
"""Procedural Beodeul Ground Batch Generator (ogv2-ground-v1).

Produces calm, toroidal-seamless, mid-tone clamped ground & paving textures for `beodeul_city`
and `beodeul-looks`, strictly verified against `tiledata/beodeul-city/ogv2-ground-v1/palette.json`
with `max_oklab_dl=20.0`, `max_adj_dl=4.8` (`pv=0`, `av=0`, `pure_black=0`).
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, pixel_sha256, verify_sprite  # noqa: E402

BATCH_DIR = ROOT / "tiledata" / "beodeul-city" / "ogv2-ground-v1"
PALETTE_PATH = BATCH_DIR / "palette.json"
PIECES_DIR = BATCH_DIR / "pieces"
LOOKS_TEX_DIR = ROOT / "tiledata" / "beodeul-looks" / "textures"

RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {
        k: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in cols]
        for k, cols in raw.items()
    }


R = load_ramps()


def h32(x: int, y: int, seed: int) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def smooth_torus_field(w: int, h: int, seed: int, rx: int = 2, ry: int = 1) -> list[list[float]]:
    """Toroidally periodic anisotropic brush field in [-1, 1] with horizontal 3/4 foreshortening."""
    raw = [[((h32(x, y, seed) / 2147483647.5) - 1.0) for x in range(w)] for y in range(h)]
    hz = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            acc, ws = 0.0, 0.0
            for dx in range(-rx, rx + 1):
                wt = float(rx + 1 - abs(dx))
                acc += wt * raw[y][(x + dx) % w]
                ws += wt
            hz[y][x] = acc / ws
    out = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            acc, ws = 0.0, 0.0
            for dy in range(-ry, ry + 1):
                wt = float(ry + 1 - abs(dy))
                acc += wt * hz[(y + dy) % h][x]
                ws += wt
            out[y][x] = acc / ws
    pk = max(abs(out[y][x]) for y in range(h) for x in range(w)) or 1.0
    return [[out[y][x] / pk for x in range(w)] for y in range(h)]


def clean_orphans(buf: list[list[RGBA]], passes: int = 1) -> list[list[RGBA]]:
    h, w = len(buf), len(buf[0])
    cur = [row[:] for row in buf]
    for _ in range(passes):
        nxt = [row[:] for row in cur]
        for y in range(h):
            for x in range(w):
                c = cur[y][x]
                n4 = (
                    cur[y][(x - 1) % w],
                    cur[y][(x + 1) % w],
                    cur[(y - 1) % h][x],
                    cur[(y + 1) % h][x],
                )
                if c not in n4:
                    nxt[y][x] = Counter(n4).most_common(1)[0][0]
        cur = nxt
    return cur


def best_torus_roll(buf: list[list[RGBA]]) -> list[list[RGBA]]:
    """Select the toroidal phase shift (ox, oy) that minimizes boundary seam ratio (zero pixel change on torus)."""
    h, w = len(buf), len(buf[0])
    lum = [[0.2126 * buf[y][x][0] + 0.7152 * buf[y][x][1] + 0.0722 * buf[y][x][2] for x in range(w)] for y in range(h)]
    best_ox, best_oy = 0, 0
    best_seam = 999.0
    step = 1 if w <= 16 else 2
    for oy in range(0, h, step):
        wy = sum(abs(lum[oy][x] - lum[(oy - 1) % h][x]) for x in range(w)) / w
        for ox in range(0, w, step):
            wx = sum(abs(lum[y][ox] - lum[y][(ox - 1) % w]) for y in range(h)) / h
            s = 0.5 * (wx + wy)
            if s < best_seam:
                best_seam = s
                best_ox, best_oy = ox, oy
    return [[buf[(y + best_oy) % h][(x + best_ox) % w] for x in range(w)] for y in range(h)]


def to_img(buf: list[list[RGBA]]) -> Image.Image:
    buf = best_torus_roll(buf)
    h, w = len(buf), len(buf[0])
    im = Image.new("RGBA", (w, h))
    im.putdata([c for row in buf for c in row])
    return im


def make_organic_ground(
    w: int,
    h: int,
    ramp_4: list[RGBA],
    seed: int,
    *,
    rx: int = 2,
    ry: int = 1,
    tuft_density: int = 0,
) -> Image.Image:
    """Calm 4-tone toroidal natural turf / earth / sand / moss surface."""
    c0, c1, c2, c3 = ramp_4
    f1 = smooth_torus_field(w, h, seed, rx=rx, ry=ry)
    f2 = smooth_torus_field(w, h, seed + 101, rx=max(1, rx - 1), ry=1)
    buf: list[list[RGBA]] = [[c1] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            v = 0.72 * f1[y][x] + 0.28 * f2[y][x]
            if v < -0.34:
                buf[y][x] = c0
            elif v > 0.44:
                buf[y][x] = c3
            elif v > 0.12:
                buf[y][x] = c2
            else:
                buf[y][x] = c1
    buf = clean_orphans(buf, passes=1)
    if tuft_density > 0:
        # Place subtle 2-3px horizontal leaf/clover strokes strictly inside interior/torus
        for k in range(tuft_density):
            tx = (h32(k, 7, seed + 303) % (w - 4)) + 2
            ty = (h32(k, 19, seed + 509) % (h - 4)) + 2
            buf[ty][tx] = c2
            buf[ty][(tx + 1) % w] = c3
            buf[(ty + 1) % h][tx] = c0
            buf[(ty + 1) % h][(tx + 1) % w] = c2
    return to_img(buf)


def make_ashlar_courses(
    w: int,
    h: int,
    ramp_4: list[RGBA],
    courses: list[tuple[int, int, list[int]]],
    seed: int,
    *,
    broken_mortar_mod: int = 4,
) -> Image.Image:
    """Staggered stone/brick courses whose mortar joints NEVER fall on x=0,w-1 or y=0,h-1."""
    m_col, body_a, body_b, hi_col = ramp_4
    buf: list[list[RGBA]] = [[body_a] * w for _ in range(h)]
    grain = smooth_torus_field(w, h, seed, rx=2, ry=1)

    for ci, (y0, ch, splits) in enumerate(courses):
        pts = sorted(splits)
        segs = list(zip(pts, pts[1:] + [pts[0] + w]))
        for si, (sx0, sx1) in enumerate(segs):
            sw = sx1 - sx0
            base = body_b if (ci + si) % 2 == 0 else body_a
            alt = body_a if base == body_b else body_b
            for dy in range(ch):
                yy = (y0 + dy) % h
                for dx in range(sw):
                    xx = (sx0 + dx) % w
                    g = grain[yy][xx]
                    col = alt if g > 0.38 else base
                    buf[yy][xx] = col

            # Soft broken horizontal joint at bottom of course (dy = ch - 1) & subtle top bevel (dy = 0)
            my = (y0 + ch - 1) % h
            by = y0 % h
            for dx in range(sw):
                xx = (sx0 + dx) % w
                if h32(xx, ci, seed + 17) % broken_mortar_mod != 0:
                    buf[my][xx] = m_col
                if 1 <= dx <= sw - 2 and h32(xx, ci, seed + 31) % 3 != 0:
                    buf[by][xx] = hi_col

            # Soft vertical joint at sx0
            vx = sx0 % w
            bx = (sx0 + 1) % w
            for dy in range(ch):
                yy = (y0 + dy) % h
                if h32(si, yy, seed + 47) % broken_mortar_mod != 0:
                    buf[yy][vx] = m_col
                elif 1 <= dy <= ch - 2:
                    buf[yy][bx] = hi_col

    return to_img(buf)


def make_herringbone(w: int, h: int, ramp_4: list[RGBA], seed: int) -> Image.Image:
    """True 90-degree interlocking herringbone brick weave (4x2 / 2x4 stepped L-chevrons), calm grad <= 12."""
    c0, c1, c2, c3 = ramp_4
    brick_id = [
        [0, 0, 0, 0, 1, 1, 2, 2],
        [3, 3, 0, 0, 1, 1, 2, 2],
        [3, 3, 4, 4, 4, 4, 2, 2],
        [3, 3, 5, 5, 4, 4, 6, 6],
        [7, 7, 5, 5, 8, 8, 6, 6],
        [7, 7, 5, 5, 8, 8, 6, 6],
        [7, 7, 9, 9, 8, 8, 1, 1],
        [0, 0, 9, 9, 9, 9, 1, 1],
    ]
    buf: list[list[RGBA]] = [[c1] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            ux, uy = (x + 2) % 8, (y + 3) % 8
            bid = brick_id[uy][ux]
            bid_l = brick_id[uy][(ux - 1) % 8]
            bid_u = brick_id[(uy - 1) % 8][ux]
            tone = c2 if (bid % 2 == 0) else c1
            # Soft mortar on top/left brick seam (never placing c0 adjacent to c3)
            if bid != bid_u and ((x + seed) % 2 == 0):
                buf[y][x] = c0
            elif bid != bid_l and ((y + seed) % 2 == 0):
                buf[y][x] = c0
            elif bid == bid_u and bid == bid_l and ((x + y) % 4 == 0) and tone == c2:
                buf[y][x] = c3
            else:
                buf[y][x] = tone
    return to_img(buf)


def make_plank_road(w: int, h: int, ramp_4: list[RGBA], seed: int) -> Image.Image:
    """Horizontal timber boardwalk planks with staggered butt joints off edges."""
    c0, c1, c2, c3 = ramp_4
    buf: list[list[RGBA]] = [[c1] * w for _ in range(h)]
    grain = smooth_torus_field(w, h, seed, rx=3, ry=1)
    plank_seams = {2, 7, 13}
    row_id_of = [0, 0, 0, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 0, 0]
    butt_per_row = {0: 10, 1: 4, 2: 13}
    for y in range(h):
        rid = row_id_of[y % 16]
        bx = butt_per_row[rid]
        for x in range(w):
            if (y % 16) in plank_seams:
                buf[y][x] = c0 if ((x + y) % 4 != 0) else c1
            elif (x % 16) == bx and (y % 16) not in plank_seams:
                buf[y][x] = c0
            elif ((y - 1) % 16) in plank_seams:
                buf[y][x] = c3 if grain[y][x] > -0.15 else c2
            else:
                buf[y][x] = c2 if grain[y][x] > 0.1 else c1
    return to_img(buf)


def make_soft_cobble(w: int, h: int, ramp_4: list[RGBA], seed: int) -> Image.Image:
    """Rounded river/courtyard cobbles (3x2..4x3) in soft warm stone, zero noisy black pits."""
    c0, c1, c2, c3 = ramp_4
    buf: list[list[RGBA]] = [[c1] * w for _ in range(h)]
    centers = []
    rows_n = h // 4
    cols_n = w // 4
    for gy in range(rows_n):
        for gx in range(cols_n):
            ox = (gx * 4 + (2 if gy % 2 else 0) + (h32(gx, gy, seed) % 2)) % w
            oy = (gy * 4 + 2) % h
            tone = c2 if (gx + gy + h32(gx, gy, seed + 9)) % 2 == 0 else c1
            centers.append((ox, oy, tone))

    for y in range(h):
        for x in range(w):
            best_d = 999.0
            best_c = (0, 0, c1)
            second_d = 999.0
            for cx, cy, tone in centers:
                dx = min((x - cx) % w, (cx - x) % w)
                dy = min((y - cy) % h, (cy - y) % h) * 1.25
                d = dx * dx + dy * dy
                if d < best_d:
                    second_d = best_d
                    best_d = d
                    best_c = (cx, cy, tone)
                elif d < second_d:
                    second_d = d
            cx, cy, tone = best_c
            if second_d - best_d < 2.1:
                buf[y][x] = c0 if (x + y) % 3 != 0 else c1
            else:
                # Top-left highlight inside stone
                rel_x = ((x - cx + w // 2) % w) - w // 2
                rel_y = ((y - cy + h // 2) % h) - h // 2
                if rel_x <= 0 and rel_y <= 0 and best_d <= 2.2:
                    buf[y][x] = c3
                else:
                    buf[y][x] = tone
    return to_img(buf)


def build_all() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    LOOKS_TEX_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    # 1) Core beodeul_city canonical 16x16 + 32x32 macro ground pieces
    pieces: list[tuple[str, str, Image.Image, str]] = [
        (
            "bd-g-meadow-base",
            "버들항 햇볕 풀밭 기본 16×16",
            make_organic_ground(16, 16, R["beodeul_meadow"][1:5], 101, rx=2, ry=1, tuft_density=2),
            "기본 풀밭(#737) 정본 교체용 16×16 저대비 잔디",
        ),
        (
            "bd-g-meadow-macro",
            "버들항 햇볕 풀밭 매크로 32×32",
            make_organic_ground(32, 32, R["beodeul_meadow"][1:5], 107, rx=3, ry=1, tuft_density=7),
            "2×2 매크로 잔디 참조 원판(32×32, 배포 팩 수록용 — 정본 4×4 풀밭은 beodeul-ogv2-v2 가 적용)",
        ),
        (
            "bd-g-paving-roman",
            "버들항 로마 석회암 길 포석 16×16",
            make_ashlar_courses(
                16,
                16,
                R["roman_road"][1:5],
                [(3, 8, [5, 13]), (11, 8, [2, 10])],
                201,
                broken_mortar_mod=4,
            ),
            "길 포석(#3221) 정본 교체용 16×16 따뜻한 석회암 포석",
        ),
        (
            "bd-g-paving-macro",
            "버들항 로마 석회암 길 포석 매크로 32×32",
            make_ashlar_courses(
                32,
                32,
                R["roman_road"][1:5],
                [(3, 8, [5, 16, 26]), (11, 8, [2, 12, 22]), (19, 8, [7, 18, 28]), (27, 8, [3, 14, 24])],
                209,
                broken_mortar_mod=4,
            ),
            "길 포석 2×2 매크로 참조 원판(32×32, 배포 팩 수록용 — 정본 47-블롭 길 포석은 beodeul-ogv2-v2 가 적용)",
        ),
        (
            "bd-g-plaza-ashlar",
            "버들항 광장 사암 판석 16×16",
            make_ashlar_courses(
                16,
                16,
                R["plaza_ashlar"][1:5],
                [(5, 8, [6]), (13, 8, [14])],
                301,
                broken_mortar_mod=5,
            ),
            "광장 판석(#1509) 정본 교체용 16×16 대형 판석",
        ),
        (
            "bd-g-plaza-macro",
            "버들항 광장 사암 판석 매크로 32×32",
            make_ashlar_courses(
                32,
                32,
                R["plaza_ashlar"][1:5],
                [(5, 11, [6, 21]), (16, 10, [13, 28]), (26, 11, [3, 18])],
                307,
                broken_mortar_mod=5,
            ),
            "광장 판석 2×2 매크로 참조 원판(32×32, 배포 팩 수록용 — 정본 47-블롭 광장 판석은 beodeul-ogv2-v2 가 적용)",
        ),
        (
            "bd-g-track-earth",
            "버들항 시골 다진 흙길 16×16",
            make_organic_ground(16, 16, R["packed_earth"][1:5], 401, rx=3, ry=1, tuft_density=0),
            "모랫길/흙길(#23175) 정본 교체용 16×16 다진 흙",
        ),
        (
            "bd-g-yard-flag",
            "버들항 마당 판석 32×32",
            make_ashlar_courses(
                32,
                32,
                R["pale_flagstone"][1:5],
                [(4, 11, [5, 19]), (15, 10, [11, 26]), (25, 11, [3, 17])],
                501,
                broken_mortar_mod=5,
            ),
            "마당 판석 2×2 참조 원판(32×32, 배포 팩 전용 — 정본 시트 마당 오토타일은 beodeul-ogv2-v2 가 교체)",
        ),
        (
            "bd-g-yard-dirt",
            "버들항 마당 다진 흙 32×32",
            make_organic_ground(32, 32, R["packed_earth"][0:4], 509, rx=3, ry=1, tuft_density=0),
            "마당 다진 흙 2×2 참조 원판(32×32, 배포 팩 전용 — 정본 시트 마당 오토타일은 beodeul-ogv2-v2 가 교체)",
        ),
        (
            "bd-g-yard-cobble",
            "버들항 마당 둥근 돌 32×32",
            make_soft_cobble(32, 32, R["soft_cobble"][1:5], 521),
            "마당 자갈 2×2 참조 원판(32×32, 배포 팩 전용 — 정본 시트 마당 오토타일은 beodeul-ogv2-v2 가 교체)",
        ),
    ]

    # 2) All 14 beodeul-looks 16x16 textures (explicit piece IDs for ledger provenance tracking)
    looks_textures: list[tuple[str, str, str, Image.Image]] = [
        ("looks-ground-clover", "ground-clover", "이끼·토끼풀 바닥", make_organic_ground(16, 16, R["moss_clover"][1:5], 601, rx=2, ry=1, tuft_density=3)),
        ("looks-ground-dry", "ground-dry", "마른 짧은 풀", make_organic_ground(16, 16, R["dry_steppe"][1:5], 607, rx=2, ry=1, tuft_density=2)),
        ("looks-ground-earth", "ground-earth", "다져진 맨흙", make_organic_ground(16, 16, R["packed_earth"][1:5], 613, rx=3, ry=1, tuft_density=0)),
        ("looks-ground-lush", "ground-lush", "짙은 풀 바닥", make_organic_ground(16, 16, R["lush_meadow"][1:5], 619, rx=2, ry=1, tuft_density=3)),
        ("looks-ground-sand", "ground-sand", "바닷가 모래", make_organic_ground(16, 16, R["coastal_sand"][1:5], 631, rx=3, ry=1, tuft_density=0)),
        ("looks-ground-terra", "ground-terra", "붉은 흙 바닥", make_organic_ground(16, 16, R["terra_red"][1:5], 641, rx=3, ry=1, tuft_density=0)),
        (
            "looks-road-brick",
            "road-brick",
            "붉은 벽돌 길",
            make_ashlar_courses(16, 16, R["herring_brick"][1:5], [(3, 5, [4, 12]), (8, 6, [1, 9]), (14, 5, [6, 14])], 701, broken_mortar_mod=4),
        ),
        ("looks-road-dirt", "road-dirt", "다진 흙길", make_organic_ground(16, 16, R["packed_earth"][0:4], 709, rx=3, ry=1, tuft_density=0)),
        (
            "looks-road-flag",
            "road-flag",
            "옅은 판석 길",
            make_ashlar_courses(16, 16, R["pale_flagstone"][1:5], [(4, 8, [5, 13]), (12, 8, [2, 10])], 719, broken_mortar_mod=5),
        ),
        ("looks-road-gravel", "road-gravel", "부드러운 자갈길", make_soft_cobble(16, 16, R["soft_cobble"][1:5], 727)),
        ("looks-road-plank", "road-plank", "목재 널길", make_plank_road(16, 16, R["oak_plank"][1:5], 733)),
        ("looks-plaza-cobble", "plaza-cobble", "둥근 자갈 광장", make_soft_cobble(16, 16, R["roman_road"][1:5], 739)),
        ("looks-plaza-herring", "plaza-herring", "엇갈린 벽돌 광장", make_herringbone(16, 16, R["herring_brick"][1:5], 743)),
        (
            "looks-plaza-slate",
            "plaza-slate",
            "점판암 광장",
            make_ashlar_courses(16, 16, R["warm_slate"][1:5], [(5, 8, [6, 14]), (13, 8, [2, 10])], 751, broken_mortar_mod=5),
        ),
    ]

    spec_items = []
    all_ok = True

    with tempfile.TemporaryDirectory(prefix="bd-ground-v1-stage-") as tmp_str:
        tmp = Path(tmp_str)
        staged_publishes: list[tuple[Path, list[Path]]] = []

        for pid, ko_name, im, desc in pieces:
            tmp_p = tmp / f"{pid}.png"
            im.save(tmp_p)
            rep = verify_sprite(tmp_p, allowed, forbid_pure_black=True, max_oklab_dl=20.0, max_adj_dl=4.8)
            if not rep.ok or rep.opaque_pixels != im.width * im.height:
                print(f"[FAIL] {pid}: {rep.errors}", file=sys.stderr)
                all_ok = False
            staged_publishes.append((tmp_p, [PIECES_DIR / f"{pid}.png"]))
            spec_items.append(
                {
                    "id": pid,
                    "name": ko_name,
                    "description": desc,
                    "w": im.width // 16,
                    "h": im.height // 16,
                    "place": "ground",
                    "tags": ["beodeul_city", "ground", "terrain", "low-contrast"],
                    "pixelSha256": rep.pixel_sha256,
                }
            )

        for pid, tid, ko_name, im in looks_textures:
            tmp_p = tmp / f"{pid}.png"
            im.save(tmp_p)
            rep = verify_sprite(tmp_p, allowed, forbid_pure_black=True, max_oklab_dl=20.0, max_adj_dl=4.8)
            if not rep.ok or rep.opaque_pixels != im.width * im.height:
                print(f"[FAIL] {pid}: {rep.errors}", file=sys.stderr)
                all_ok = False
            staged_publishes.append((tmp_p, [PIECES_DIR / f"{pid}.png", LOOKS_TEX_DIR / f"{tid}.png"]))
            spec_items.append(
                {
                    "id": pid,
                    "name": f"겉모습 · {ko_name}",
                    "description": f"beodeul-looks/{tid}.png 저대비 토로이달 재질 (16×16)",
                    "w": 1,
                    "h": 1,
                    "place": "ground",
                    "tags": ["beodeul_looks", "ground", "terrain", tid],
                    "pixelSha256": pixel_sha256(tmp_p),
                }
            )

        if not all_ok:
            raise SystemExit(1)

        for src_p, dst_list in staged_publishes:
            for dst_p in dst_list:
                shutil.copyfile(src_p, dst_p)

    gen_script = "scripts/content/beodeul-ground-ogv2/generate_beodeul_ground_v1.py"
    spec = {
        "packId": "beodeul-ogv2-ground-v1",
        "title": "버들항 저대비 바닥·포석·겉모습 재질 v1",
        "summary": "Procedurally generated mid-tone clamped ground & paving textures for beodeul_city (#737/#3221/#1509/#23175) and beodeul-looks",
        "method": "procedural",
        "aiGenerated": False,
        "engine": gen_script,
        "credits": gen_script,
        "license": "CC0",
        "palette": "palette.json",
        "waiver": "owner-ogv2-beodeul-ground-2026-11-29",
        "piecesDir": "pieces",
        "items": spec_items,
    }
    (BATCH_DIR / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated & verified {len(spec_items)} terrain sprites -> {PIECES_DIR}")


if __name__ == "__main__":
    build_all()
