"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b08 (1 sprite).

Target:
  - bd-eco-grove-corner-nw (80x80 px = 5x5 tiles, formClass=A, decal=False):
    L-shaped 3/4 northwest corner tree cluster framing a forest clearing.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 15) -> None:
    """Paint a chunky stepped pixel tuft block with notched corners (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if (notch & 1) and dx == 0 and dy == 0:
                    continue
                if (notch & 2) and dx == w - 1 and dy == 0:
                    continue
                if (notch & 4) and dx == 0 and dy == h - 1:
                    continue
                if (notch & 8) and dx == w - 1 and dy == h - 1:
                    continue
            c.P(x + dx, y + dy, mat, t)


def dome_tuft(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 3/4 keyaki dome tuft (tapered top & bottom, full mid-rib, zero corner horns)."""
    if w < 5 or h < 4:
        pad(c, x, y, max(2, w), max(2, h), mat, t, notch=15)
        return
    # Stepped top cap, full middle band, tapered lower belly
    top_in = max(2, w // 5)
    bot_in = max(1, w // 6)
    pad(c, x + top_in, y, max(2, w - 2 * top_in), 2, mat, t, notch=3)
    pad(c, x + 1, y + 1, max(3, w - 2), max(2, h - 2), mat, t, notch=15)
    pad(c, x, y + 2, w, max(2, h - 4), mat, t, notch=15)
    pad(c, x + bot_in, y + h - 2, max(2, w - 2 * bot_in), 2, mat, t, notch=12)


def oak_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mat: str = "foliage",
    sun_crown: bool = True,
    deep_belly: bool = True,
    seed: int = 0,
) -> None:
    """Sculpt one 3D clay broadleaf lobe from stepped 2-5px keyaki leaf tufts.

    45-deg top-left lighting + strict sel-out:
      - Sunlit top-left tufts stay open on tones 4..5 (never wrapped in dark ring).
      - Mid body uses stepped clusters of tones 2..3 with internal leaf-pocket steps.
      - Darkest shades 0..1 sit strictly on bottom-right overhangs & inter-lobe crevices.
    """
    # 1. Base dome silhouette in cool shadow green (tone 2) + shaded bottom-right cup (tones 0..1)
    dome_tuft(c, x, y, w, h, mat, 2)
    if deep_belly:
        dome_tuft(c, x + w // 4, y + h - 4, max(4, w - w // 4 - 1), 4, mat, 0)
        pad(c, x + w - 4, y + h // 3 + 1, 4, max(3, h // 2 - 1), mat, 0, notch=15)
    dome_tuft(c, x + 2, y + h - 5, max(4, w - 3), 4, mat, 1)
    pad(c, x + w - 5, y + 3, 4, max(3, h - 6), mat, 1, notch=15)

    # 2. Core mid-green tuft mass with clustered texture & left leaf-tip projections (tone 3)
    mw, mh = max(4, w - 3), max(3, h - 4)
    dome_tuft(c, x + 1, y + 1, mw, mh, mat, 3)
    cw, ch = max(3, w - 6), max(2, h - 6)
    c.F(
        x + 2,
        y + 2,
        cw,
        ch,
        lambda wx, wy, lx, ly: tex_cluster(wx, wy, mat, 3, s=seed + 17, scale=3, amt=0.28),
    )
    # Asymmetric 2-4px serrated leaf-tip tufts on left & lower-mid ribs
    pad(c, x, y + 3 + (seed % 2), 3, max(2, h // 3), mat, 3, notch=5)
    if w >= 12 and h >= 9:
        # Internal shaded leaf-pocket steps breaking broad areas into 2-4 sub-tufts
        pad(c, x + w // 2 + 1, y + h // 2, 4, 2, mat, 1, notch=0)
        pad(c, x + w // 3, y + h // 2 + 1, 4, 2, mat, 2, notch=0)
        pad(c, x + w // 2 - 1, y + h // 3, 3, 2, mat, 2, notch=0)

    # 3. Sunlit 45-deg top-left olive-green stepped crown tufts (tone 4, open silhouette edge!)
    tw = max(4, (w * 3) // 5)
    th = max(3, (h * 3) // 5 - 1)
    dome_tuft(c, x + 1, y, tw, th, mat, 4)
    pad(c, x, y + 2, max(3, tw - 2), max(2, th - 2), mat, 4, notch=5)
    if w >= 11:
        pad(c, x + tw - 1, y + 2 + (seed % 2), max(3, w - tw - 3), 3, mat, 4, notch=3)
        pad(c, x + 3, y + th, max(3, tw // 2), 2, mat, 4, notch=12)

    # 4. Bright chartreuse crown catchlight tufts (tone 5, contiguous 3-6px clusters)
    if sun_crown:
        hw = max(3, min(6, w // 3 + 1))
        tx = x + max(2, tw // 5 + 1)
        pad(c, tx, y, hw, 2, mat, 5, notch=3)
        pad(c, tx - 1, y + 1, hw, 2, mat, 5, notch=0)
        if w >= 11 and h >= 8:
            pad(c, x + 2, y + 3, max(2, hw - 2), 2, mat, 5, notch=0)
        if w >= 14:
            pad(c, tx + hw + 1, y + 1 + (seed % 2), 3, 2, mat, 5, notch=0)


def bark_trunk(
    c: MaterialCanvas,
    slices: list[tuple[int, int, int]],
    *,
    canopy_shadow_rows: int = 3,
    seed: int = 0,
) -> None:
    """Sculpt a sturdy >=4px 3/4 furrowed oak trunk from `(x_left, y, width)` slices."""
    for idx, (x, y, w) in enumerate(slices):
        in_cast = idx < canopy_shadow_rows
        for dx in range(w):
            if in_cast:
                t = 1 if (dx == 0 and idx == canopy_shadow_rows - 1) else 0
            elif dx == 0:
                t = 3 if ((idx + seed) % 5 != 4) else 2
            elif dx == 1 and w >= 5:
                t = 3 if ((idx + seed) % 3 == 0) else 2
            elif dx == w - 1:
                t = 0
            elif dx >= w - 2 and w >= 5:
                t = 0 if ((idx + seed) % 2 == 0) else 1
            else:
                furrow = (dx == w // 2) and ((idx + seed) % 4 in (1, 2))
                t = 1 if (furrow or dx > w // 2) else 2
            c.P(x + dx, y, "bark", t)


def root_buttress(c: MaterialCanvas, cx: int, by: int, span: int) -> None:
    """Paint 3/4 flared oak root toes with sunlit left ridge, front toe, and shaded clefts."""
    pad(c, cx - span, by - 2, 4, 2, "bark", 3, notch=1)
    pad(c, cx - span - 1, by - 1, 5, 2, "bark", 2, notch=4)
    pad(c, cx - 2, by - 2, 4, 3, "bark", 2, notch=0)
    c.HL(cx - 2, by - 2, 3, "bark", 3)
    c.R(cx - 3, by - 1, 2, 2, "bark", 0)
    c.R(cx + 2, by - 1, 2, 2, "bark", 0)
    pad(c, cx + span - 3, by - 2, 4, 2, "bark", 1, notch=2)
    pad(c, cx + span - 2, by - 1, 4, 2, "bark", 0, notch=8)


def mossy_corner_boulder(c: MaterialCanvas, x: int, y: int) -> None:
    """Sculpt a 14x10 stepped mossy slate outcrop at the inner L-bend (~40% 3/4 top plane)."""
    pad(c, x + 1, y + 4, 13, 6, "stone", 1, notch=12)
    pad(c, x + 8, y + 4, 6, 6, "stone", 0, notch=10)
    pad(c, x + 2, y + 5, 6, 4, "stone", 2, notch=0)
    c.R(x + 7, y + 5, 2, 4, "stone", 0)
    # Clear 3/4 top plane (rows y..y+3, stone 3..4)
    pad(c, x + 1, y + 1, 12, 3, "stone", 3, notch=3)
    pad(c, x + 2, y, 8, 3, "stone", 4, notch=3)
    c.HL(x + 2, y + 3, 7, "stone", 4)
    c.HL(x + 2, y + 4, 10, "stone", 0)
    # Lush 3/4 moss cushion draped over upper-left rock shoulder
    dome_tuft(c, x, y, 7, 5, "moss", 3)
    pad(c, x + 1, y, 5, 3, "moss", 4, notch=3)
    c.R(x + 2, y, 3, 2, "moss", 5)
    c.foot_shadow(x + 1, y + 10, 12, h=2, mat="stone", t=0)


def fern_rosette(c: MaterialCanvas, cx: int, cy: int, *, mat: str = "moss") -> None:
    """Paint a chunky 2-3px frond woodland fern rosette (clear 3/4 top bowl + shaded underside)."""
    pad(c, cx - 5, cy, 11, 4, mat, 1, notch=12)
    pad(c, cx - 3, cy + 2, 7, 2, mat, 0, notch=12)
    pad(c, cx - 6, cy - 2, 5, 3, mat, 4, notch=1)
    pad(c, cx - 5, cy + 1, 4, 2, mat, 3, notch=4)
    pad(c, cx + 1, cy - 2, 5, 3, mat, 3, notch=2)
    pad(c, cx + 2, cy + 1, 4, 2, mat, 2, notch=8)
    c.R(cx - 3, cy - 2, 3, 2, mat, 5)
    c.R(cx - 1, cy - 1, 2, 2, mat, 4)


def mushroom_cluster(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a 3/4 trio of chunky woodland mushrooms (2-3px stalks + 3/4 domed caps)."""
    c.R(x + 1, y + 3, 2, 3, "fungi", 3)
    c.VL(x + 2, y + 3, 3, "fungi", 2)
    pad(c, x, y, 5, 3, "fungi", 1, notch=3)
    c.R(x + 1, y, 3, 2, "fungi", 2)
    c.R(x + 1, y, 2, 1, "fungi", 3)
    c.R(x + 5, y + 4, 2, 2, "fungi", 3)
    c.R(x + 4, y + 2, 4, 2, "fungi", 1)
    c.R(x + 4, y + 2, 2, 2, "fungi", 2)
    c.P(x + 4, y + 2, "fungi", 3)


def build_grove_corner_nw() -> None:
    """Generate bd-eco-grove-corner-nw.png (80x80 = 5x5 L-shaped NW clearing-frame grove)."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / "bd-eco-grove-corner-nw.png"
    c = MaterialCanvas(80, 80, RAMPS)

    # ── 1. DEEP WOODLAND UNDERSTORY BACKDROP (closes inner-canopy gaps organically) ──
    oak_lobe(c, 19, 25, 18, 17, mat="foliage", sun_crown=False, deep_belly=True, seed=31)
    oak_lobe(c, 42, 25, 16, 16, mat="foliage", sun_crown=False, deep_belly=True, seed=32)

    # ── 2. NORTHWEST KEYSTONE ELDER OAK TRUNK & ROOTS (visible at inner bend x=29..41, y=28..48) ──
    nw_trunk = [
        (32, 28, 7), (32, 29, 7), (32, 30, 7), (32, 31, 7),
        (32, 32, 7), (32, 33, 7), (31, 34, 8), (31, 35, 8),
        (31, 36, 8), (31, 37, 8), (31, 38, 9), (30, 39, 9),
        (30, 40, 10), (30, 41, 10), (29, 42, 11), (29, 43, 12),
        (28, 44, 14), (27, 45, 16),
    ]
    bark_trunk(c, nw_trunk, canopy_shadow_rows=4, seed=1)
    root_buttress(c, 35, 46, 7)
    c.foot_shadow(26, 46, 18, h=2, mat="foliage", t=0)

    # Forked primary limbs reaching up-left and up-right into the NW keystone crown
    bark_trunk(c, [(26, 25, 4), (28, 26, 4), (29, 27, 4), (31, 28, 4)], canopy_shadow_rows=1, seed=2)
    bark_trunk(c, [(39, 25, 4), (38, 26, 4), (37, 27, 4), (36, 28, 4)], canopy_shadow_rows=2, seed=3)

    # ── 3. NORTHEAST WING OAK TRUNK & EAST UNDERSTORY SHRUB (rooted at y=45, x=52..65) ──
    ne_trunk = [
        (56, 28, 6), (56, 29, 6), (56, 30, 6), (56, 31, 6),
        (56, 32, 6), (55, 33, 7), (55, 34, 7), (55, 35, 7),
        (55, 36, 7), (55, 37, 7), (54, 38, 8), (54, 39, 8),
        (53, 40, 9), (53, 41, 10), (52, 42, 11), (51, 43, 13),
    ]
    bark_trunk(c, ne_trunk, canopy_shadow_rows=3, seed=4)
    root_buttress(c, 57, 44, 6)
    c.foot_shadow(50, 44, 15, h=2, mat="foliage", t=0)

    # East-end border shrub tapering the NE arm (x=63..78, y=27..43)
    oak_lobe(c, 64, 29, 14, 13, mat="moss", sun_crown=True, deep_belly=True, seed=9)
    oak_lobe(c, 62, 26, 12, 11, mat="foliage", sun_crown=True, deep_belly=False, seed=10)
    c.foot_shadow(64, 42, 13, h=2, mat="foliage", t=0)

    # ── 4. NORTH-ARM OVERLAPPING CANOPIES (NW Keystone Oak + NE Wing Oak) ──
    oak_lobe(c, 35, 9, 19, 20, sun_crown=False, deep_belly=True, seed=5)

    # NE Wing Oak Canopy (4 distinct overlapping 3D lobes: x=44..76, y=5..33)
    oak_lobe(c, 57, 13, 19, 18, sun_crown=False, deep_belly=True, seed=6)
    oak_lobe(c, 44, 12, 17, 18, sun_crown=True, deep_belly=True, seed=7)
    oak_lobe(c, 49, 5, 21, 16, sun_crown=True, deep_belly=False, seed=8)
    oak_lobe(c, 55, 16, 18, 15, sun_crown=True, deep_belly=True, seed=11)
    # Deep inter-tree shadow crease between NW keystone & NE wing oak
    dome_tuft(c, 43, 11, 7, 18, "foliage", 0)
    dome_tuft(c, 45, 9, 5, 14, "foliage", 1)

    # NW Keystone Elder Oak Canopy (5 distinct overlapping 3D lobes: x=4..47, y=2..33)
    oak_lobe(c, 27, 11, 20, 20, sun_crown=False, deep_belly=True, seed=12)
    oak_lobe(c, 5, 11, 19, 18, sun_crown=True, deep_belly=True, seed=13)
    oak_lobe(c, 14, 2, 23, 17, sun_crown=True, deep_belly=False, seed=14)
    oak_lobe(c, 8, 6, 18, 15, sun_crown=True, deep_belly=False, seed=15)
    oak_lobe(c, 18, 15, 22, 16, sun_crown=True, deep_belly=True, seed=16)

    # ── 5. INNER CONCAVE CLEARING BEND: MOSSY SLATE BOULDER, ROOTS, SHRUBS & FUNGI ──
    oak_lobe(c, 45, 35, 12, 10, mat="moss", sun_crown=True, deep_belly=True, seed=18)
    c.foot_shadow(46, 45, 10, h=2, mat="foliage", t=0)
    fern_rosette(c, 59, 44, mat="moss")

    # Stepped mossy slate outcrop anchored right beside NW trunk roots (x=37..51, y=42..52)
    mossy_corner_boulder(c, 37, 42)
    bark_trunk(
        c,
        [(36, 43, 3), (37, 44, 3), (38, 45, 3), (39, 46, 3), (39, 47, 3), (40, 48, 3)],
        canopy_shadow_rows=0,
        seed=19,
    )
    mushroom_cluster(c, 50, 47)
    # Chunky 2-3px woodland bluebell blossoms framing inner rock base
    pad(c, 41, 51, 6, 3, "moss", 2, notch=3)
    c.R(41, 50, 2, 2, "bloom", 2)
    c.P(41, 50, "bloom", 3)
    c.R(45, 51, 2, 2, "bloom", 1)
    c.P(45, 51, "bloom", 2)

    # ── 6. SOUTHWEST WING OAK (FOREGROUND WEST ARM OF THE L: rooted at y=74, x=11..25) ──
    dome_tuft(c, 12, 28, 19, 10, "foliage", 0)

    sw_trunk = [
        (16, 55, 6), (16, 56, 6), (16, 57, 6), (16, 58, 6),
        (16, 59, 6), (15, 60, 7), (15, 61, 7), (15, 62, 7),
        (15, 63, 7), (15, 64, 8), (14, 65, 8), (14, 66, 9),
        (14, 67, 9), (13, 68, 10), (13, 69, 11), (12, 70, 12),
        (11, 71, 14),
    ]
    bark_trunk(c, sw_trunk, canopy_shadow_rows=3, seed=21)
    root_buttress(c, 18, 72, 6)
    c.foot_shadow(10, 72, 16, h=2, mat="foliage", t=0)

    bark_trunk(c, [(12, 52, 3), (13, 53, 3), (14, 54, 4)], canopy_shadow_rows=1, seed=22)
    bark_trunk(c, [(22, 52, 3), (21, 53, 3), (20, 54, 4)], canopy_shadow_rows=2, seed=23)

    # SW Foreground Oak Canopy (4 overlapping 3D tuft lobes: x=2..35, y=28..57)
    oak_lobe(c, 18, 36, 17, 19, sun_crown=False, deep_belly=True, seed=24)
    oak_lobe(c, 2, 35, 17, 19, sun_crown=True, deep_belly=True, seed=25)
    oak_lobe(c, 7, 28, 20, 17, sun_crown=True, deep_belly=False, seed=26)
    oak_lobe(c, 11, 40, 19, 16, sun_crown=True, deep_belly=True, seed=27)

    # Foreground west-edge undergrowth shrub & fern skirt framing the SW clearing entrance
    oak_lobe(c, 23, 61, 13, 11, mat="moss", sun_crown=True, deep_belly=True, seed=28)
    c.foot_shadow(24, 72, 11, h=2, mat="foliage", t=0)
    fern_rosette(c, 9, 72, mat="moss")
    c.foot_shadow(4, 76, 10, h=2, mat="foliage", t=0)

    c.save(out_path)
    print(f"Generated {out_path} ({c.w}x{c.h})")


if __name__ == "__main__":
    build_grove_corner_nw()
