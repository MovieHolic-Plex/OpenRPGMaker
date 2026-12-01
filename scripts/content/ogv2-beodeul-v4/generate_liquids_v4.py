#!/usr/bin/env python3
"""OGv2 Beodeul City v4 — 6 Special Animated Liquid Autotiles (8f & 12f @ 8fps).

Generates 56 toroidal-seamless 64x64 master PNGs in `tiledata/beodeul-ogv2-v4/liquid_pieces/`
and synthesizes 47-blob + 4x4 (16-body) animated autotile cells + 288x240 showcase sheets in
`tiledata/beodeul-ogv2-v4/liquid_autotile/` and `tiledata/beodeul-ogv2-v4/liquid_assembled/`:
  1. water-surf-foam       (8f @ 8fps) — 해안 파도 포말 물
  2. water-mountain-rapid  (8f @ 8fps) — 계곡 흰 급류 물
  3. water-hot-spring      (12f @ 8fps) — 노천 온천 김 물
  4. water-starlight-mana  (12f @ 8fps) — 별빛 마력 샘물 (천년여정 영혼성소·성소)
  5. liquid-poison-mire    (8f @ 8fps) — 독성 기포 웅덩이 (괴물사냥꾼 하수도·괴물 늪)
  6. liquid-molten-lava    (8f @ 8fps) — 용암 균열·불티
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-beodeul-v2"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-beodeul-v3"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
import autotile_engine as AT  # noqa: E402
from generate_terrains_v3 import c, h32, _mode64, _brush_grain, _stamp_wrap, srgb_to_oklab_l  # noqa: E402
from build_autotiles_v3 import synthesize_animated_water  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
V2_PIECES_DIR = ROOT / "tiledata" / "beodeul-ogv2-v2" / "pieces"
BUNDLE_DIR = ROOT / "tiledata" / "beodeul-ogv2-v4"
PIECES_DIR = BUNDLE_DIR / "liquid_pieces"
AUTOTILE_DIR = BUNDLE_DIR / "liquid_autotile"
ASSEMBLED_DIR = BUNDLE_DIR / "liquid_assembled"

TAU = 2.0 * math.pi


def make_water_surf_foam(frame: int) -> Image.Image:
    """1. 8f rolling coastal surf & receding seafoam."""
    s0 = c("glass", 2)   # L=38.6 deep coastal swell
    s1 = c("glass", 3)   # L=50.0 sea turquoise
    s2 = c("teal", 3)    # L=62.0 surf body
    s3 = c("glass", 4)   # L=62.2 churning wave
    s4 = c("glass", 5)   # L=74.8 bright seafoam crest
    s5 = c("coolwhite", 4) # L=90.3 whitecap foam
    phi = TAU * (frame / 8.0)
    grain = _brush_grain(64, 64, 6101, rx=3, ry=1)
    im = Image.new("RGBA", (64, 64), s2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            und = y + 2.5 * math.sin(TAU * x / 64.0 + 0.8) + 1.2 * math.sin(TAU * (3 * x) / 64.0 - 0.5)
            wave = math.sin(TAU * (2.0 * und) / 64.0 - phi)
            sub = _mode64(x, y, 2, 1, 1.3 + phi)
            v = 0.54 * wave + 0.22 * sub + 0.24 * grain[y][x]
            if v < -0.38:
                px[x, y] = s0
            elif v < -0.06:
                px[x, y] = s1
            elif v < 0.24:
                px[x, y] = s2
            elif v < 0.48:
                px[x, y] = s3
            elif v < 0.68:
                px[x, y] = s4
            else:
                px[x, y] = s5
    foam_lines = [
        (4, 8), (22, 10), (41, 7), (56, 11),
        (10, 26), (30, 28), (49, 25),
        (6, 44), (25, 47), (45, 43), (58, 48),
        (15, 59), (37, 61),
    ]
    for idx, (fx, fy) in enumerate(foam_lines):
        cy = (fy + frame * 2) % 64
        cx = (fx + (1 if (frame + idx) % 4 < 2 else 0)) % 64
        _stamp_wrap(px, 64, 64, cx, cy, [
            (0, 0, s4), (1, 0, s5), (2, 0, s5), (3, 0, s5), (4, 0, s4),
            (1, -1, s3), (2, -1, s4), (1, 1, s0), (2, 1, s0), (3, 1, s1),
        ])
    return im


def make_water_mountain_rapid(frame: int) -> Image.Image:
    """2. 8f fast churning white-water mountain torrent."""
    r0 = c("glass", 2)   # dark boulder-eddy trough
    r1 = c("blue", 2)    # swift current
    r2 = c("glass", 3)   # churning mid
    r3 = c("glass", 4)   # aerated water
    r4 = c("glass", 5)   # spray
    r5 = c("coolwhite", 4) # white torrent crest
    phi = TAU * (frame / 8.0)
    grain = _brush_grain(64, 64, 6203, rx=4, ry=1)
    im = Image.new("RGBA", (64, 64), r2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            sw1 = _mode64(x, y, 1, 3, 0.2 + 2.0 * phi)
            sw2 = _mode64(x, y, 3, -2, 1.9 - phi)
            v = 0.46 * sw1 + 0.30 * sw2 + 0.38 * grain[y][x]
            if v < -0.36:
                px[x, y] = r0
            elif v < -0.08:
                px[x, y] = r1
            elif v < 0.20:
                px[x, y] = r2
            elif v < 0.46:
                px[x, y] = r3
            elif v < 0.66:
                px[x, y] = r4
            else:
                px[x, y] = r5
    # Fast 2px/frame horizontal white-water streaks + submerged river rock eddies
    streaks = [
        (3, 5), (19, 9), (35, 4), (51, 11),
        (9, 19), (27, 23), (44, 17), (59, 25),
        (5, 34), (22, 39), (39, 33), (55, 41),
        (13, 50), (31, 55), (48, 49), (61, 58),
    ]
    for idx, (sx, sy) in enumerate(streaks):
        cx = (sx + frame * 2) % 64
        cy = (sy + ((frame + idx) % 2)) % 64
        _stamp_wrap(px, 64, 64, cx, cy, [
            (0, 0, r4), (1, 0, r5), (2, 0, r5), (3, 0, r4), (4, 0, r3),
            (0, 1, r0), (1, 1, r0), (2, 1, r1),
        ])
    return im


def make_water_hot_spring(frame: int) -> Image.Image:
    """3. 12f warm milky-turquoise onsen/hot-spring water with rising & fading steam wisps."""
    h0 = c("teal", 2)      # L=49.7 warm mineral depth
    h1 = c("teal", 3)      # L=62.0 milky jade-turquoise
    h2 = c("glass", 4)     # L=62.2 warm spring body
    h3 = c("teal", 4)      # L=73.9 mineral turquoise glow
    h4 = c("glass", 5)     # L=74.8 milky surface sheen
    st = c("coolwhite", 4) # L=90.3 rising steam wisp
    phi = TAU * (frame / 12.0)
    grain = _brush_grain(64, 64, 6307, rx=3, ry=2)
    im = Image.new("RGBA", (64, 64), h2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            w1 = _mode64(x, y, 1, 2, 0.7 + phi)
            w2 = _mode64(x, y, -2, 1, 2.0 - phi)
            v = 0.48 * w1 + 0.32 * w2 + 0.28 * grain[y][x]
            if v < -0.34:
                px[x, y] = h0
            elif v < -0.04:
                px[x, y] = h1
            elif v < 0.28:
                px[x, y] = h2
            elif v < 0.56:
                px[x, y] = h3
            else:
                px[x, y] = h4
    # 12-frame rising S-curve steam wisps at staggered phases
    wisps = [(10, 16, 0), (34, 22, 4), (54, 14, 8), (20, 44, 2), (44, 50, 6), (8, 56, 10)]
    for wx, wy, off in wisps:
        age = (frame + off) % 12
        if age < 9:
            ry = (wy - age // 2) % 64
            rx = (wx + (1 if age in (2, 3, 6, 7) else 0)) % 64
            if age < 3:
                _stamp_wrap(px, 64, 64, rx, ry, [(0, 0, st), (1, 0, h4), (0, -1, h4)])
            elif age < 6:
                _stamp_wrap(px, 64, 64, rx, ry, [(0, 0, st), (1, -1, st), (0, -1, h4), (1, -2, h4)])
            else:
                _stamp_wrap(px, 64, 64, rx, ry, [(0, -1, h4), (1, -2, st)])
    return im


def make_water_starlight_mana(frame: int) -> Image.Image:
    """4. 12f elven_journey soul_sanctuary / elven sanctuary astral mana spring with twinkling starlight."""
    m0 = c("navy", 1)      # deep astral indigo
    m1 = c("navy", 2)      # night-sky sanctuary depth
    m2 = c("blue", 2)      # royal mana blue
    m3 = c("glass", 3)     # luminous ether teal
    m4 = c("glass", 5)     # cyan mana shimmer
    gold = c("yellow", 4)  # golden starlight twinkle
    star = c("white", 5)   # bright astral cross-sparkle
    phi = TAU * (frame / 12.0)
    grain = _brush_grain(64, 64, 6409, rx=3, ry=2)
    im = Image.new("RGBA", (64, 64), m2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            w1 = _mode64(x, y, 1, 2, 0.5 + phi)
            w2 = _mode64(x, y, -2, 3, 1.8 - phi)
            w3 = _mode64(x, y, 3, 1, 2.6 + phi)
            v = 0.45 * w1 + 0.35 * w2 + 0.20 * w3 + 0.25 * grain[y][x]
            if v < -0.38:
                px[x, y] = m0
            elif v < -0.08:
                px[x, y] = m1
            elif v < 0.26:
                px[x, y] = m2
            elif v < 0.58:
                px[x, y] = m3
            else:
                px[x, y] = m4
    stars = [
        (8, 9, 0, True), (26, 14, 3, False), (48, 8, 6, True), (58, 22, 9, False),
        (15, 29, 5, False), (37, 33, 1, True), (53, 41, 8, True),
        (11, 49, 10, True), (29, 55, 4, False), (45, 58, 7, True),
    ]
    for sx, sy, off, is_gold in stars:
        age = (frame + off) % 12
        core = gold if is_gold else star
        halo = m4
        if age == 0:
            _stamp_wrap(px, 64, 64, sx, sy, [(0, 0, halo)])
        elif age in (1, 3):
            _stamp_wrap(px, 64, 64, sx, sy, [(0, 0, core), (-1, 0, halo), (1, 0, halo)])
        elif age == 2:
            _stamp_wrap(px, 64, 64, sx, sy, [
                (0, 0, star), (-1, 0, core), (1, 0, core), (0, -1, core), (0, 1, core),
            ])
        elif age == 4:
            _stamp_wrap(px, 64, 64, sx, sy, [(0, 0, halo)])
    return im


def make_liquid_poison_mire(frame: int) -> Image.Image:
    """5. 8f monster_hunter sewer / swamp-hag toxic venomous mire with swelling & popping bubbles."""
    p0 = c("foliage", 0)   # dark toxic abyss
    p1 = c("foliage", 2)   # deep venom green
    p2 = c("lawn", 2)      # murky acid-moss body
    p3 = c("foliage", 4)   # toxic green swirl
    p4 = c("foliage", 5)   # bright acid slick
    p5 = c("foliage", 6)   # popping gas bubble highlight
    phi = TAU * (frame / 8.0)
    grain = _brush_grain(64, 64, 6503, rx=2, ry=2)
    im = Image.new("RGBA", (64, 64), p2)
    px = im.load()
    for y in range(64):
        for x in range(64):
            w1 = _mode64(x, y, 1, 2, 0.9 + phi)
            w2 = _mode64(x, y, -2, 1, 2.3 - phi)
            w3 = _mode64(x, y, 3, 2, 1.1 + phi)
            v = 0.46 * w1 + 0.34 * w2 + 0.20 * w3 + 0.28 * grain[y][x]
            if v < -0.38:
                px[x, y] = p0
            elif v < -0.08:
                px[x, y] = p1
            elif v < 0.24:
                px[x, y] = p2
            elif v < 0.54:
                px[x, y] = p3
            else:
                px[x, y] = p4
    bubbles = [
        (10, 10, 0), (31, 14, 2), (52, 9, 5),
        (18, 28, 4), (42, 26, 7), (58, 33, 1),
        (9, 46, 6), (28, 50, 3), (48, 54, 0),
    ]
    for bx, by, off in bubbles:
        age = (frame + off) % 8
        if age == 0:
            _stamp_wrap(px, 64, 64, bx, by, [(0, 0, p4), (1, 0, p3)])
        elif age == 1:
            _stamp_wrap(px, 64, 64, bx, by, [(0, 0, p5), (1, 0, p4), (0, 1, p1), (1, 1, p4)])
        elif age == 2:
            _stamp_wrap(px, 64, 64, bx, by, [
                (0, -1, p4), (1, -1, p4), (-1, 0, p4), (0, 0, p5), (1, 0, p3), (2, 0, p4),
                (0, 1, p0), (1, 1, p0),
            ])
        elif age == 3:
            _stamp_wrap(px, 64, 64, bx, by, [(-2, 0, p4), (2, 0, p4), (0, -2, p4), (0, 2, p3)])
    return im


def make_liquid_molten_lava(frame: int) -> Image.Image:
    """6. 8f glowing molten lava crust & magma fissures with rising sparks."""
    l0 = c("brick", 1)     # dark cooled basalt crust
    l1 = c("maple", 2)     # deep crimson magma edge
    l2 = c("red", 3)       # hot red lava
    l3 = c("orange", 3)    # glowing orange magma river
    l4 = c("yellow", 3)    # incandescent golden fissure
    l5 = c("yellow", 5)    # white-gold magma core / spark
    phi = TAU * (frame / 8.0)
    grain = _brush_grain(64, 64, 6607, rx=2, ry=2)
    im = Image.new("RGBA", (64, 64), l1)
    px = im.load()
    for y in range(64):
        for x in range(64):
            w1 = _mode64(x, y, 1, 2, 0.4 + phi)
            w2 = _mode64(x, y, -2, 3, 1.6 - phi)
            w3 = _mode64(x, y, 3, 1, 2.8 + phi)
            v = 0.48 * w1 + 0.32 * w2 + 0.20 * w3 + 0.30 * grain[y][x]
            if v < -0.22:
                px[x, y] = l0
            elif v < 0.06:
                px[x, y] = l1
            elif v < 0.30:
                px[x, y] = l2
            elif v < 0.50:
                px[x, y] = l3
            elif v < 0.66:
                px[x, y] = l4
            else:
                px[x, y] = l5
    sparks = [(14, 15, 0), (39, 22, 3), (55, 12, 6), (22, 43, 2), (47, 51, 5)]
    for sx, sy, off in sparks:
        age = (frame + off) % 8
        if age < 5:
            _stamp_wrap(px, 64, 64, (sx + (age % 2)) % 64, (sy - age) % 64, [(0, 0, l5), (0, 1, l3)])
    return im


LIQUID_SPECS: list[tuple[str, str, int, callable, dict[str, object]]] = [
    (
        "water-surf-foam",
        "bd-v4-liq-surf-foam",
        8,
        make_water_surf_foam,
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.2,
            "seed": 6101,
            "bank_top_col": ("cream", 3),
            "bank_face_cols": [("straw", 3), ("stone", 3)],
            "wet_rim_col": ("glass", 3),
            "shallow_col": ("glass", 4),
            "foam_col": ("coolwhite", 4),
        },
    ),
    (
        "water-mountain-rapid",
        "bd-v4-liq-mountain-rapid",
        8,
        make_water_mountain_rapid,
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.0,
            "seed": 6203,
            "bank_top_col": ("flagstone", 3),
            "bank_face_cols": [("stone", 2), ("flagstone", 1)],
            "wet_rim_col": ("glass", 2),
            "shallow_col": ("glass", 4),
            "foam_col": ("coolwhite", 4),
        },
    ),
    (
        "water-hot-spring",
        "bd-v4-liq-hot-spring",
        12,
        make_water_hot_spring,
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.4,
            "seed": 6307,
            "bank_top_col": ("stone", 3),
            "bank_face_cols": [("stone", 2), ("flagstone", 2)],
            "wet_rim_col": ("teal", 2),
            "shallow_col": ("teal", 3),
            "foam_col": ("coolwhite", 4),
        },
    ),
    (
        "water-starlight-mana",
        "bd-v4-liq-starlight-mana",
        12,
        make_water_starlight_mana,
        {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.8,
            "seed": 6409,
            "bank_top_col": ("coolwhite", 3),
            "bank_face_cols": [("coolwhite", 2), ("stone", 2)],
            "wet_rim_col": ("navy", 2),
            "shallow_col": ("glass", 3),
            "foam_col": ("yellow", 4),
        },
    ),
    (
        "liquid-poison-mire",
        "bd-v4-liq-poison-mire",
        8,
        make_liquid_poison_mire,
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.4,
            "seed": 6503,
            "bank_top_col": ("moss", 1),
            "bank_face_cols": [("soil", 1), ("moss", 0)],
            "wet_rim_col": ("foliage", 1),
            "shallow_col": ("foliage", 3),
            "foam_col": ("foliage", 5),
        },
    ),
    (
        "liquid-molten-lava",
        "bd-v4-liq-molten-lava",
        8,
        make_liquid_molten_lava,
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 4.2,
            "seed": 6607,
            "bank_top_col": ("asphalt", 2),
            "bank_face_cols": [("asphalt", 1), ("ink", 1)],
            "wet_rim_col": ("brick", 2),
            "shallow_col": ("red", 3),
            "foam_col": ("orange", 4),
        },
    ),
]


def main() -> None:
    for d in (PIECES_DIR, AUTOTILE_DIR, ASSEMBLED_DIR):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)
    out_grass = Image.open(V2_PIECES_DIR / "bd-v2-ter-meadow-grass.png").convert("RGBA")

    for slug, stem, n_frames, fn, cfg in LIQUID_SPECS:
        for f in range(n_frames):
            im = fn(f)
            out_p = PIECES_DIR / f"{stem}-f{f}.png"
            im.save(out_p, optimize=True)
            res = verify_sprite(
                out_p,
                pal,
                forbid_pure_black=True,
                max_oklab_dl=72.0,
                max_adj_dl=18.0,
            )
            if not res.ok or res.opaque_pixels != 4096:
                raise RuntimeError(f"{stem}-f{f} failed verify_sprite: {res}")

        frames_res = synthesize_animated_water(slug, PIECES_DIR, stem, out_grass, cfg, n_frames=n_frames)
        cell_dir = AUTOTILE_DIR / slug
        cell_dir.mkdir(parents=True)
        for f, (cells, bodies_16, sheet) in enumerate(frames_res):
            for m in AT.CANON:
                cells[m].save(cell_dir / f"m{m:03d}_f{f}.png", optimize=True)
            for idx, bim in enumerate(bodies_16):
                bim.save(cell_dir / f"b{idx:02d}_f{f}.png", optimize=True)
            sheet.save(ASSEMBLED_DIR / f"bd-v4-at-{slug}-f{f}.png", optimize=True)
        print(f"PASS liquid {n_frames:2d}f {slug:24s} -> 47x{n_frames} canon + 16x{n_frames} bodies + {n_frames}x 288x240 sheets")


if __name__ == "__main__":
    main()
