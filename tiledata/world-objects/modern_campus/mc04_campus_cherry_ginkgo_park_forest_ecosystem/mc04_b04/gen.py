#!/usr/bin/env python3
"""mc04_b04 generator: 8 palette-locked 3/4 campus ecosystem sprites (incl. 5 walkable decals).

Items (fable-city.json):
  1. mc-w04-craft-agri-apiary-box     (32x32, 2x2, formClass B)               [hook: yellow bees]
  2. mc-w04-fauna-firefly-creek-reeds (32x32, 2x2, formClass A)               [hook: yellow fireflies]
  3. mc-w04-fungi-arboretum-glow      (32x32, 2x2, formClass A)               [hook: teal/blue glow]
  4. mc-w04-flora-sakura-petal-carpet (32x32, 2x2, formClass C, decal=True)
  5. mc-w04-flora-ginkgo-yellow-carpet(32x32, 2x2, formClass C, decal=True)
  6. mc-w04-flora-clover-lawn-mat     (32x32, 2x2, formClass C, decal=True)
  7. mc-w04-water-rain-petal-puddle   (32x32, 2x2, formClass C, decal=True)   [hook: blue water]
  8. mc-w04-flora-garden-stepstones   (32x32, 2x2, formClass C, decal=True)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

DECAL_IDS = {
    "mc-w04-flora-sakura-petal-carpet",
    "mc-w04-flora-ginkgo-yellow-carpet",
    "mc-w04-flora-clover-lawn-mat",
    "mc-w04-water-rain-petal-puddle",
    "mc-w04-flora-garden-stepstones",
}


# ── Shared Craft Primitives ──────────────────────────────────────────────────


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chamfered pixel cluster (zero 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def paint_spans(
    c: MaterialCanvas,
    x_off: int,
    y_off: int,
    spans: list[tuple[int, int]],
    mat: str,
    base_t: int,
    *,
    seed: int = 11,
) -> None:
    """Fill organic horizontal spans with 2x2 cluster variation."""
    n = c.ramp_len(mat)
    for dy, (x0, x1) in enumerate(spans):
        for px in range(x_off + x0, x_off + x1 + 1):
            py = y_off + dy
            _, ct = tex_cluster(px, py, mat, base_t, s=seed, scale=2, amt=0.44)
            c.P(px, py, mat, max(0, min(n - 1, ct)))


def soft_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 7) -> None:
    """Grounded 2px contact shadow for non-decal props (4px ink 0/1 cluster modulation)."""
    for dy in range(h):
        ins = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(ins, max(ins, w - ins)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                fade = dx < ins + 2 or dx >= w - ins - 2
                tone = 1 if (fade or ((dx + seed + dy * 2) // 4) % 2 == 1) else 0
                c.P(px, py, "ink", tone)


def pebble_34(c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, mat: str, seed: int = 5) -> None:
    """Sculpt a compact 3/4 stone with clear horizontal top plane & shaded front."""
    n = c.ramp_len(mat)
    for dy in range(top_h):
        ins = 1 if (dy == 0 and w >= 5) else 0
        for dx in range(ins, w - ins):
            _, ct = tex_cluster(x + dx, y + dy, mat, min(n - 2, 4), s=seed, scale=2, amt=0.40)
            c.P(x + dx, y + dy, mat, ct)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), mat, min(n - 1, 5))
    for dy in range(front_h):
        ins = 1 if (dy == front_h - 1 and w >= 5) else 0
        for dx in range(ins, w - ins):
            bt = 2 if dx < (w * 2) // 3 else 1
            if dy == front_h - 1:
                bt = max(0, bt - 1)
            c.P(x + dx, y + top_h + dy, mat, bt)


def break_large_uniform_runs(c: MaterialCanvas, max_run_area: int = 7) -> None:
    """Subtly step 2x2 micro-clusters inside uniform regions so fl stays <= 0.04."""
    for y in range(0, c.h - 1, 2):
        for x in range(0, c.w - 1, 2):
            g0 = c.get(x, y)
            if g0 is None:
                continue
            mat, t = g0
            same = sum(
                1
                for dy in range(-1, 3)
                for dx in range(-1, 4)
                if c.get(x + dx, y + dy) == g0
            )
            if same >= max_run_area:
                n = c.ramp_len(mat)
                nt = t + 1 if (t < n - 2 and ((x // 2 + y // 2) % 2 == 0)) else max(0, t - 1)
                if nt == t and t + 1 < n:
                    nt = t + 1
                c.P(x, y, mat, nt)
                if c.get(x + 1, y) == g0:
                    c.P(x + 1, y, mat, nt)


def selout_prop(c: MaterialCanvas) -> None:
    """Selective 45-deg top-left outlining for non-decal 3D objects."""
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in ("ink", "yellow", "orange", "teal", "glass", "coolwhite"):
                continue
            mat, tone = cur
            up = y == 0 or snap[y - 1][x] is None
            dn = y == c.h - 1 or snap[y + 1][x] is None
            rt = x == c.w - 1 or snap[y][x + 1] is None
            if dn and not up:
                c.P(x, y, mat, min(tone, 1))
            elif rt and not up and y > c.h // 2:
                c.P(x, y, mat, min(tone, 1))


# ── 1. mc-w04-craft-agri-apiary-box (32x32) [hook: yellow bees] ──────────────


def _paint_bee(c: MaterialCanvas, x: int, y: int, facing_right: bool = True) -> None:
    """Stamp a chunky 3x3 orbiting golden honeybee (bright yellow body + stripe + wing glint)."""
    # Upper wing glint (2x1 coolwhite 5)
    c.HL(x + (0 if facing_right else 1), y, 2, "coolwhite", 5)
    # Plump 3px bee abdomen/thorax with bright yellow 5 & darkwood stripe
    if facing_right:
        c.P(x, y + 1, "yellow", 5)
        c.P(x + 1, y + 1, "darkwood", 2)
        c.P(x + 2, y + 1, "yellow", 5)
        c.HL(x, y + 2, 2, "yellow", 4)
    else:
        c.P(x, y + 1, "yellow", 5)
        c.P(x + 1, y + 1, "darkwood", 2)
        c.P(x + 2, y + 1, "yellow", 4)
        c.HL(x + 1, y + 2, 2, "yellow", 5)


def build_craft_agri_apiary_box(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-craft-agri-apiary-box (32x32): 3/4 painted campus beehive box w/ honey glint & bees."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Apiary meadow lawn & white-clover tufts beneath hive stand (y=23..28)
    paint_spans(c, 4, 24, [(3, 20), (1, 22), (0, 23), (1, 22), (3, 20)], "foliage", 3, seed=13)
    pad(c, 4, 23, 5, 3, "moss", 4)
    pad(c, 23, 24, 5, 3, "moss", 3)
    # Little clover bloom beside hive stand
    c.R(5, 24, 2, 2, "white", 6)

    # 2. Sturdy wooden apiary stand legs & alighting landing board (y=21..27, x=7..24)
    c.R(8, 24, 3, 4, "wood", 4)
    c.VL(10, 24, 4, "wood", 2)
    c.R(21, 24, 3, 4, "wood", 3)
    c.VL(23, 24, 4, "darkwood", 1)
    # Sloped 3/4 cedar landing board projecting forward at y=22..24
    c.box3(7, 22, 18, 2, 2, "cedar", tt=5, ft=3, seed=19)

    # 3. Two-tier painted wooden Langstroth beehive supers (x=8..23, y=12..22)
    # Lower brood box (painted clean campus cream-white, y=17..22)
    c.box3(8, 17, 16, 1, 5, "cream", tt=5, ft=4, seed=29)
    c.R(19, 17, 5, 6, "cream", 2)  # 3/4 shaded right side plane of brood box!
    c.HL(9, 19, 4, "kinari", 2)    # recessed hand-grip cleat on front face
    # Dark hive entrance slot + golden honey glint spilling onto landing board!
    c.R(10, 21, 7, 2, "darkwood", 1)
    c.HL(11, 22, 5, "yellow", 5)
    c.HL(12, 23, 4, "orange", 4)

    # Upper honey super (warm painted pastel cream/yellow-tinted wood, y=12..17)
    c.HL(8, 17, 16, "kinari", 2)  # crisp tier seam shadow between supers
    for py in range(12, 17):
        for px in range(8, 24):
            mat = "cream"
            bt = 5 if px < 19 else 3
            if py == 12:
                bt = max(2, bt - 2)  # under-lid overhang shadow!
            _, ct = tex_cluster(px, py, mat, bt, s=37, scale=2, amt=0.38)
            c.P(px, py, mat, max(2, ct))
    c.HL(9, 14, 4, "kinari", 3)  # upper recessed hand-grip
    # Golden honey drip glint peeking under the telescoping roof rim!
    c.HL(13, 12, 4, "yellow", 5)
    c.R(14, 13, 2, 2, "yellow", 5)
    c.P(15, 14, "orange", 4)

    # 4. Overhanging 3/4 telescoping metal-clad hive roof lid (x=7..24, y=5..12 -> 6px clear horizontal top!)
    c.box3(7, 5, 18, 5, 2, "coolwhite", tt=5, ft=3, seed=43)
    # Bright 45-deg top-left sunlit roof plane + crisp front bevel
    for py in range(6, 9):
        for px in range(8, 20):
            _, ct = tex_cluster(px, py, "white", 6 if px < 15 else 5, s=51, scale=2, amt=0.35)
            c.P(px, py, "white", ct)
    c.HL(8, 9, 12, "white", 6)
    c.R(20, 6, 4, 6, "steel", 3)  # 3/4 right-side galvanized lid trim

    # 5. Three orbiting golden honeybees (`yellow` 4..5 hook!)
    _paint_bee(c, 3, 9, facing_right=True)
    _paint_bee(c, 26, 8, facing_right=False)
    _paint_bee(c, 25, 16, facing_right=False)

    selout_prop(c)
    break_large_uniform_runs(c)
    soft_foot_shadow(c, 5, 28, 22, h=2, seed=11)
    return c


# ── 2. mc-w04-fauna-firefly-creek-reeds (32x32) [hook: yellow fireflies] ─────


def _reed_blade(c: MaterialCanvas, pts: list[tuple[int, int, int]], mat: str, hi: int, mid: int, lo: int) -> None:
    """Paint a curving 2-3px wide 3/4 reed blade [(x, y, width), ...]."""
    for px, py, w in pts:
        c.P(px, py, mat, hi)
        if w >= 2:
            c.P(px + 1, py, mat, mid if w == 3 else lo)
        if w >= 3:
            c.P(px + 2, py, mat, lo)


def _cattail(c: MaterialCanvas, x: int, y_top: int, h_head: int, y_bot: int) -> None:
    """Sculpt a 3/4 cylindrical brown cattail spike + straw tip + 2px green stalk."""
    c.VL(x + 1, y_top - 2, 2, "straw", 5)
    c.P(x + 2, y_top - 1, "straw", 3)
    for py in range(y_top + h_head, y_bot + 1):
        c.P(x + 1, py, "foliage", 4)
        c.P(x + 2, py, "foliage", 2)
    c.HL(x + 1, y_top, 2, "cedar", 5)
    for dy in range(1, h_head):
        py = y_top + dy
        c.P(x, py, "cedar", 5 if dy < h_head - 1 else 4)
        c.P(x + 1, py, "wood", 4)
        c.P(x + 2, py, "wood", 2)
        if dy < h_head - 1:
            c.P(x + 3, py, "darkwood", 1)


def _firefly(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a chunky glowing golden firefly (2x2 yellow 5/cream 6 lantern + warm orange/yellow halo tab)."""
    c.R(x, y, 3, 2, "yellow", 4)
    c.P(x, y, "cream", 6)
    c.P(x + 1, y, "yellow", 5)
    c.P(x + 1, y + 1, "orange", 4)


def build_fauna_firefly_creek_reeds(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-fauna-firefly-creek-reeds (32x32): 3/4 waterside cattail reeds w/ hovering golden fireflies."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Creekside blue water pocket & wet mossy stones at base (y=21..27)
    paint_spans(c, 4, 22, [(4, 20), (1, 23), (0, 24), (1, 23), (3, 21)], "blue", 3, seed=17)
    c.HL(7, 24, 6, "glass", 5)
    c.HL(18, 25, 5, "teal", 4)

    # Back shaded midori reed blades
    for bl in (
        [(7, 9, 2), (8, 11, 2), (8, 13, 3), (9, 15, 3), (9, 17, 3), (10, 19, 3), (10, 21, 3)],
        [(16, 6, 2), (16, 8, 2), (15, 10, 3), (15, 12, 3), (15, 14, 3), (15, 16, 3), (15, 18, 3), (15, 20, 3)],
        [(25, 9, 2), (24, 11, 2), (23, 13, 3), (22, 15, 3), (22, 17, 3), (21, 19, 3), (21, 21, 3)],
    ):
        _reed_blade(c, bl, "midori", 4, 3, 1)

    # Mid vibrant green & foliage sword bladesarching left and right
    for bl, m in (
        ([(3, 13, 2), (4, 14, 2), (5, 15, 3), (6, 17, 3), (7, 19, 3), (8, 21, 3), (9, 23, 3)], "green"),
        ([(11, 7, 2), (11, 9, 2), (12, 11, 3), (12, 13, 3), (12, 15, 3), (13, 17, 3), (13, 19, 3), (13, 21, 3)], "foliage"),
        ([(20, 8, 2), (19, 10, 2), (19, 12, 3), (18, 14, 3), (18, 16, 3), (18, 18, 3), (18, 20, 3), (18, 22, 3)], "foliage"),
        ([(28, 13, 2), (27, 14, 2), (26, 16, 3), (25, 18, 3), (24, 20, 3), (23, 22, 3)], "green"),
    ):
        _reed_blade(c, bl, m, 5, 4, 2)

    # Three staggered 3/4 brown cattail spikes
    _cattail(c, 9, 6, 7, 22)
    _cattail(c, 16, 8, 7, 23)
    _cattail(c, 22, 11, 6, 23)

    # Foreground wet creek pebbles & warm firefly-kissed moss tufts (y=22..27)
    pebble_34(c, 4, 22, 7, 3, 3, "stone", seed=23)
    pebble_34(c, 13, 23, 7, 2, 3, "kawara", seed=31)
    pebble_34(c, 21, 22, 7, 3, 3, "stone", seed=37)
    pad(c, 9, 21, 5, 3, "moss", 5)  # firefly-lit moss tuft!
    pad(c, 18, 21, 4, 3, "moss", 4)

    # Warm golden firefly bounce highlights on adjacent reed blades
    c.VL(8, 12, 3, "moss", 5)
    c.VL(19, 13, 3, "moss", 5)

    # Four hovering golden fireflies (`yellow` 4..5 + `cream` 6 + `orange` 4 hook!)
    _firefly(c, 4, 7)
    _firefly(c, 14, 3)
    _firefly(c, 25, 6)
    _firefly(c, 21, 15)

    selout_prop(c)
    break_large_uniform_runs(c)
    soft_foot_shadow(c, 4, 28, 24, h=2, seed=19)
    return c


# ── 3. mc-w04-fungi-arboretum-glow (32x32) [hook: teal/blue glow] ────────────


def _glow_shroom(c: MaterialCanvas, cx: int, y_cap: int, rx: int, h_cap: int, h_stalk: int) -> None:
    """Sculpt a 3/4 bioluminescent mushroom: glowing teal/glass/blue cap + cyan-lit stalk."""
    # Cyan-lit stalk (2-3px wide) with glowing under-cap gill crease
    sw = 3 if rx >= 4 else 2
    sx = cx - sw // 2
    for dy in range(h_stalk):
        py = y_cap + h_cap - 1 + dy
        for dx in range(sw):
            mat = "glass" if dx == 0 else ("teal" if dx == 1 else "blue")
            tone = 6 if (dy == 0 and dx == 0) else (5 if dx == 0 else 4 if dx == 1 else 3)
            c.P(sx + dx, py, mat, tone)

    # Broad 3/4 domed-table mushroom cap showing clear glowing horizontal top plane + luminous rim!
    for dy in range(h_cap):
        ins = 2 if (dy == 0 and rx >= 5) else (1 if dy in (0, h_cap - 1) else 0)
        x0, x1 = cx - rx + ins, cx + rx - ins
        for px in range(x0, x1 + 1):
            nx = (px - cx) / max(1.0, float(rx))
            if dy == h_cap - 1:
                # Glowing bioluminescent gill rim!
                c.P(px, y_cap + dy, "glass" if abs(nx) < 0.55 else "teal", 6 if abs(nx) < 0.55 else 4)
            elif dy <= 1 and nx < 0.3:
                c.P(px, y_cap + dy, "glass", 6 if nx < -0.1 else 5)
            elif nx < 0.25:
                c.P(px, y_cap + dy, "teal", 5 if dy <= h_cap // 2 else 4)
            elif nx < 0.65:
                c.P(px, y_cap + dy, "teal" if dy == 1 else "blue", 4)
            else:
                c.P(px, y_cap + dy, "blue", 3 if dy < h_cap - 2 else 2)


def build_fungi_arboretum_glow(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-fungi-arboretum-glow (32x32): 3/4 glowing cyan-teal specimen mushrooms on mossy bark."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp mossy nurse-bark log slab & arboretum rock bed (x=3..28, y=17..27)
    # 3/4 horizontal mossy bark top shelf (y=17..22) + furrowed dark bark front face (y=22..27)
    for y in range(17, 28):
        ins = 2 if y in (17, 27) else (1 if y in (18, 26) else 0)
        for x in range(3 + ins, 29 - ins):
            if y < 22:
                # Mossy bark top plane bathed in cyan-teal bioluminescent bounce light!
                dist = min(abs(x - 11), abs(x - 19))
                if dist <= 3 and y >= 19:
                    mat, bt = ("teal", 3 if dist <= 1 else 2)
                else:
                    mat = "moss" if (x // 2 + y) % 2 == 0 else "foliage"
                    bt = 4 if x < 17 else 3
                _, ct = tex_cluster(x, y, mat, bt, s=43, scale=2, amt=0.42)
                c.P(x, y, mat, max(1, ct))
            else:
                # Furrowed nurse-bark front wall
                plate = (x // 3 + y) % 3
                mat = "wood" if plate != 0 else "darkwood"
                bt = 3 if (x < 16 and y < 25) else 2 if y < 26 else 1
                c.P(x, y, mat, bt)

    # Small arboretum metal/white botanical specimen tag staked at front-left (x=4..9, y=22..27)
    c.box3(4, 22, 6, 3, 2, "coolwhite", tt=5, ft=3, seed=57)
    c.HL(5, 23, 4, "blue", 3)  # tiny specimen catalog bar on label

    # 2. Five staggered 3/4 bioluminescent cyan-teal & blue specimen mushrooms!
    _glow_shroom(c, 10, 8, 4, 4, 6)   # back-left medium shroom
    _glow_shroom(c, 22, 9, 4, 4, 6)   # back-right medium shroom
    _glow_shroom(c, 16, 4, 5, 5, 11)  # tall central hero specimen shroom
    _glow_shroom(c, 7, 14, 3, 4, 4)   # front-left young sprout
    _glow_shroom(c, 24, 15, 3, 3, 4)  # front-right young sprout

    # Floating 2x2 bioluminescent cyan spore clusters (zero 1px dots)
    c.R(5, 6, 2, 2, "glass", 6)
    c.R(25, 5, 2, 2, "teal", 5)

    selout_prop(c)
    break_large_uniform_runs(c)
    soft_foot_shadow(c, 5, 28, 22, h=2, seed=29)
    return c


# ── 4. mc-w04-flora-sakura-petal-carpet (32x32, decal=True) ──────────────────


def _petal_ribbon(c: MaterialCanvas, x: int, y: int, spans: list[tuple[int, int]], seed: int = 31) -> None:
    """Paint a wind-swept irregular 3/4 sakura petal drift ribbon (pink 2..5 + white 5..6flakes)."""
    h = len(spans)
    for dy, (x0, x1) in enumerate(spans):
        for dx in range(x0, x1 + 1):
            px, py = x + dx, y + dy
            if dy == 0 and (dx + seed) % 3 != 0:
                mat, t = ("white" if (dx + seed) % 2 == 0 else "pink"), (6 if (dx + seed) % 2 == 0 else 5)
            elif dy == h - 1 and dx > (x0 + x1) // 2:
                mat, t = "pink", 2
            else:
                base = 5 if dy <= h // 2 else 4
                _, ct = tex_cluster(px, py, "pink", base, s=seed, scale=2, amt=0.48)
                mat, t = ("white", 6) if (ct >= 5 and (px + py + seed) % 5 == 0) else ("pink", max(2, min(5, ct)))
            c.P(px, py, mat, t)


def build_flora_sakura_petal_carpet(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-flora-sakura-petal-carpet (32x32, decal=True): Walkable cherry petal drift on green lawn.

    Occupies all 4 16x16 cells, >=35% transparent, zero foot_shadow.
    """
    c = MaterialCanvas(32, 32, ramps)

    # Continuous wind-swept S-curve lawn turf bed with natural grassy notches across all 4 quadrants
    lawn_patches = [
        (3, 4, [(3, 10), (1, 13), (0, 14), (1, 12), (4, 10)]),
        (16, 4, [(2, 9), (0, 11), (1, 11), (3, 9)]),
        (7, 10, [(3, 13), (1, 16), (0, 17), (0, 16), (2, 14), (5, 12)]),
        (3, 19, [(2, 11), (0, 13), (0, 14), (2, 12), (4, 9)]),
        (15, 18, [(3, 12), (0, 13), (0, 13), (1, 12), (3, 10)]),
    ]
    for lx, ly, spans in lawn_patches:
        paint_spans(c, lx, ly, spans, "lawn", 3, seed=19)
        bx0, bx1 = spans[-1]
        c.HL(lx + bx0 + 1, ly + len(spans) - 1, max(2, bx1 - bx0 - 1), "foliage", 1)
        tx0, tx1 = spans[0]
        c.HL(lx + tx0, ly, max(2, (tx1 - tx0) // 2 + 1), "foliage", 5)

    # Flowing S-curve wind-blown cherry blossom petal drift + scattered 2x2..3x2 petal flakes!
    _petal_ribbon(c, 4, 5, [(2, 8), (0, 11), (1, 13), (5, 14)], seed=31)
    _petal_ribbon(c, 11, 10, [(2, 9), (0, 12), (1, 14), (4, 13), (7, 12)], seed=43)
    _petal_ribbon(c, 15, 19, [(2, 10), (0, 12), (1, 11), (4, 9)], seed=57)
    _petal_ribbon(c, 4, 20, [(1, 7), (0, 9), (2, 8)], seed=67)

    # Scattered airy 3x2 / 2x2 sakura blossom flakes dancing along the lawn border
    for fx, fy, fw, hi_w in ((19, 5, 5, 2), (22, 8, 3, 2), (7, 15, 4, 2), (13, 23, 3, 2)):
        c.R(fx, fy, fw, 2, "pink", 4)
        c.HL(fx, fy, hi_w, "white", 6)
        c.P(fx + fw - 1, fy + 1, "pink", 3)

    break_large_uniform_runs(c)
    return c


# ── 5. mc-w04-flora-ginkgo-yellow-carpet (32x32, decal=True) ─────────────────


def _ginkgo_fan(c: MaterialCanvas, x: int, y: int, orient: int = 0, bright: bool = True) -> None:
    """Stamp a recognizable 3/4 notched golden-yellow ginkgo fan-leaf cluster (6x4 px)."""
    hi = ("cream", 6) if bright else ("yellow", 5)
    top = ("yellow", 5) if bright else ("yellow", 4)
    mid = ("yellow", 4) if bright else ("orange", 4)
    shd = ("orange", 3) if bright else ("orange", 2)

    # Fan blade w/ characteristic center bilobed notch at top or right
    for dx in range(6):
        if dx == 3:
            continue  # bilobed ginkgo cleft notch!
        c.P(x + dx, y, hi[0] if dx < 3 else top[0], hi[1] if dx < 3 else top[1])
    c.HL(x, y + 1, 6, top[0], top[1])
    c.P(x + 3, y + 1, mid[0], mid[1])
    c.HL(x + 1, y + 2, 4, mid[0], mid[1])
    c.HL(x + 1, y + 3, 3, shd[0], shd[1])
    if orient % 2 == 0:
        c.HL(x + 2, y + 3, 2, "wood", 2)  # slender stem petiole shadow


def build_flora_ginkgo_yellow_carpet(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-flora-ginkgo-yellow-carpet (32x32, decal=True): Walkable golden ginkgo leaf drift."""
    c = MaterialCanvas(32, 32, ramps)

    # Underlying autumn moss & golden leaf-bed lobes (~50% transparent walkable decal)
    bed_patches = [
        (3, 5, [(2, 10), (0, 12), (0, 12), (1, 11), (3, 9)], "moss", 3),
        (17, 4, [(2, 9), (0, 11), (0, 11), (1, 10), (2, 8)], "straw", 3),
        (8, 12, [(2, 13), (0, 15), (0, 15), (1, 14), (2, 12)], "yellow", 3),
        (3, 19, [(2, 10), (0, 11), (0, 12), (1, 11), (3, 9)], "moss", 2),
        (16, 19, [(2, 11), (0, 12), (0, 13), (1, 12), (2, 10)], "orange", 3),
    ]
    for bx, by, spans, bm, bt in bed_patches:
        paint_spans(c, bx, by, spans, bm, bt, seed=23)
        sx0, sx1 = spans[-1]
        c.HL(bx + sx0 + 1, by + len(spans) - 1, max(2, sx1 - sx0 - 1), "foliage", 1)

    # Overlapping golden-yellow ginkgo fan leaves layered back-to-front
    fans = [
        (4, 5, 0, True),
        (10, 6, 1, False),
        (19, 4, 0, True),
        (14, 10, 1, True),
        (8, 13, 0, True),
        (19, 13, 1, False),
        (5, 19, 0, True),
        (12, 18, 1, True),
        (18, 20, 0, True),
        (22, 22, 1, False),
    ]
    for fx, fy, ori, br in fans:
        _ginkgo_fan(c, fx, fy, orient=ori, bright=br)

    break_large_uniform_runs(c)
    return c


# ── 6. mc-w04-flora-clover-lawn-mat (32x32, decal=True) ──────────────────────


def _clover_cluster(c: MaterialCanvas, x: int, y: int, mat: str = "foliage") -> None:
    """Paint a 3/4 three-leaf clover rosette (~7x5 px)."""
    c.HL(x + 1, y, 2, mat, 5)
    c.HL(x, y + 1, 3, mat, 5)
    c.HL(x + 4, y, 2, "green", 4)
    c.HL(x + 4, y + 1, 3, "green", 3)
    c.P(x + 3, y + 2, "foliage", 1)  # central stem dimple
    c.HL(x + 2, y + 2, 3, mat, 5)
    c.HL(x + 1, y + 3, 5, mat, 4)
    c.HL(x + 2, y + 4, 3, "foliage", 1)


def _wildflower_4x4(c: MaterialCanvas, x: int, y: int, yellow_dandelion: bool = True) -> None:
    """Paint a chunky 4x4 3/4 golden dandelion head or white-clover pom bloom."""
    if yellow_dandelion:
        c.HL(x + 1, y, 2, "yellow", 5)
        c.HL(x, y + 1, 4, "yellow", 5)
        c.HL(x + 1, y + 1, 2, "orange", 4)
        c.HL(x, y + 2, 4, "yellow", 4)
        c.HL(x + 1, y + 3, 2, "orange", 3)
    else:
        c.HL(x + 1, y, 2, "white", 6)
        c.HL(x, y + 1, 4, "white", 6)
        c.P(x + 2, y + 1, "yellow", 5)
        c.HL(x, y + 2, 4, "cream", 5)
        c.HL(x + 1, y + 3, 2, "cream", 3)


def build_flora_clover_lawn_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-flora-clover-lawn-mat (32x32, decal=True): Walkable clover & dandelion/white-bloom mat."""
    c = MaterialCanvas(32, 32, ramps)

    # Multi-lobed lush clover & lawn bed (~52% opaque -> 48% transparent)
    lobes = [
        (3, 5, [(2, 9), (0, 11), (0, 11), (1, 10), (2, 8)], "foliage", 3),
        (16, 4, [(2, 9), (0, 11), (0, 11), (1, 10), (2, 8)], "lawn", 3),
        (8, 11, [(2, 13), (0, 15), (0, 15), (0, 15), (1, 14), (3, 11)], "foliage", 2),
        (3, 18, [(2, 10), (0, 12), (0, 12), (1, 11), (2, 9)], "lawn", 3),
        (16, 19, [(2, 10), (0, 12), (0, 12), (1, 11), (3, 9)], "moss", 3),
    ]
    for lx, ly, spans, lm, lt in lobes:
        paint_spans(c, lx, ly, spans, lm, lt, seed=37)

    for tx, ty, tm in ((4, 5, "foliage"), (18, 4, "moss"), (10, 11, "foliage"), (17, 12, "foliage"), (4, 18, "moss"), (17, 20, "foliage")):
        _clover_cluster(c, tx, ty, mat=tm)

    # Dandelions (yellow) & white clover blooms (white/cream)
    _wildflower_4x4(c, 8, 7, yellow_dandelion=True)
    _wildflower_4x4(c, 22, 7, yellow_dandelion=False)
    _wildflower_4x4(c, 14, 15, yellow_dandelion=True)
    _wildflower_4x4(c, 7, 21, yellow_dandelion=False)
    _wildflower_4x4(c, 22, 21, yellow_dandelion=True)

    break_large_uniform_runs(c)
    return c


# ── 7. mc-w04-water-rain-petal-puddle (32x32, decal=True) [hook: blue water] ─


def build_water_rain_petal_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-water-rain-petal-puddle (32x32, decal=True): Clear blue puddle w/ floating pink petals."""
    c = MaterialCanvas(32, 32, ramps)

    # Two interlocking organic 3/4 puddle lobes spanning all 4 16x16 cells (~50% transparent, zero shadow)
    def in_puddle(x: int, y: int) -> float:
        d1 = ((x - 12.5) / 9.8) ** 2 + ((y - 12.0) / 6.8) ** 2
        d2 = ((x - 19.5) / 9.5) ** 2 + ((y - 19.5) / 6.8) ** 2
        return min(d1, d2)

    for y in range(4, 28):
        for x in range(2, 30):
            d = in_puddle(x, y)
            if d <= 1.04:
                if d > 0.86:
                    # Damp wet pebble/earth puddle shoreline bevel (no dark cartoon ring!)
                    c.P(x, y, "stone" if y > 16 else "pavement", 3 if x < 17 else 2)
                else:
                    # Clear BLUE sky-reflecting rainwater!
                    bt = 2 if y <= 8 else (5 if (x < 16 and 10 <= y <= 16) else 4 if y >= 18 else 3)
                    _, ct = tex_cluster(x, y, "blue", bt, s=53, scale=2, amt=0.42)
                    c.P(x, y, "blue", max(1, min(5, ct)))

    # Crisp horizontal sky reflection streaks & ripple arcs on blue puddle surface
    c.R(7, 9, 6, 2, "glass", 6)
    c.HL(8, 9, 4, "coolwhite", 5)
    c.R(17, 17, 7, 2, "glass", 5)
    c.HL(18, 17, 4, "glass", 6)
    c.HL(14, 23, 6, "blue", 5)

    # Small wet lawn grass tufts kissing two opposite puddle banks
    pad(c, 3, 14, 5, 3, "foliage", 4)
    c.HL(4, 14, 3, "moss", 5)
    pad(c, 24, 11, 5, 3, "lawn", 4)

    # Four chunky floating pink-and-white sakura petal clusters + delicate glass ripple rim
    for px, py in ((9, 12), (16, 10), (13, 19), (21, 20)):
        c.HL(px - 1, py + 2, 5, "blue", 2)  # tiny water surface tension shadow under petal
        pad(c, px, py, 4, 2, "pink", 4)
        c.HL(px, py, 2, "pink", 5)
        c.P(px + 1, py, "white", 6)
        c.HL(px + 3, py + 1, 2, "glass", 5)

    break_large_uniform_runs(c)
    return c


# ── 8. mc-w04-flora-garden-stepstones (32x32, decal=True) ────────────────────


def _flat_stepstone_34(c: MaterialCanvas, x: int, y: int, w: int, top_h: int, mat: str, seed: int) -> None:
    """Sculpt a walkable low-profile 3/4 flat granite stepping stone flush in lawn grass."""
    n = c.ramp_len(mat)
    # Broad horizontal 3/4 top granite face (top_h px)
    for dy in range(top_h):
        ins = 2 if (dy in (0, top_h - 1) and w >= 10) else (1 if dy in (0, top_h - 1) else 0)
        for dx in range(ins, w - ins):
            px, py = x + dx, y + dy
            bt = 5 if dx < (w * 2) // 3 else 4
            _, ct = tex_cluster(px, py, mat, bt, s=seed, scale=2, amt=0.42)
            c.P(px, py, mat, max(3, min(n - 1, ct)))
    # Crisp 1px sunlit front bevel
    c.HL(x + 2, y + top_h - 1, max(2, w - 5), "white" if mat == "concrete" else mat, 5 if mat == "concrete" else min(n - 1, 6))
    # Low 2px shaded stone thickness rim tucked into grass (walkable flush flagstone, NO tall boulder wall)
    c.HL(x + 1, y + top_h, max(2, w - 2), mat, 2)
    c.HL(x + 2, y + top_h + 1, max(2, w - 4), mat, 1)


def build_flora_garden_stepstones(ramps: PaletteRamps) -> MaterialCanvas:
    """mc-w04-flora-garden-stepstones (32x32, decal=True): Walkable flat granite stepping stones in grass."""
    c = MaterialCanvas(32, 32, ramps)

    # Emerald lawn & moss turf cuffs framing the staggered S-curve garden stone path (~52% opaque)
    turf_lobes = [
        (3, 4, [(2, 12), (0, 14), (0, 14), (0, 14), (1, 13), (3, 11)], "lawn", 3),
        (14, 9, [(2, 13), (0, 14), (0, 15), (0, 15), (1, 14), (3, 12)], "foliage", 3),
        (4, 18, [(2, 14), (0, 16), (0, 16), (0, 16), (1, 15), (3, 13)], "lawn", 3),
        (18, 20, [(1, 9), (0, 10), (0, 10), (1, 9), (2, 8)], "moss", 3),
    ]
    for tx, ty, spans, tm, tt in turf_lobes:
        paint_spans(c, tx, ty, spans, tm, tt, seed=41)
        bx0, bx1 = spans[-1]
        c.HL(tx + bx0 + 1, ty + len(spans) - 1, max(2, bx1 - bx0 - 1), "foliage", 1)

    # Three large flat 3/4 granite stepping stones + one smaller companion stone
    _flat_stepstone_34(c, 4, 4, 12, 5, "concrete", seed=61)
    _flat_stepstone_34(c, 16, 10, 12, 5, "stone", seed=73)
    _flat_stepstone_34(c, 5, 18, 13, 6, "concrete", seed=89)
    _flat_stepstone_34(c, 20, 21, 8, 4, "ibushi", seed=97)

    # Small emerald moss/grass blades overlapping stone joints so stones feel set IN turf
    pad(c, 14, 8, 4, 2, "moss", 5)
    pad(c, 15, 16, 4, 2, "foliage", 4)
    pad(c, 17, 23, 4, 2, "moss", 4)

    break_large_uniform_runs(c)
    return c


BUILDERS = {
    "mc-w04-craft-agri-apiary-box": build_craft_agri_apiary_box,
    "mc-w04-fauna-firefly-creek-reeds": build_fauna_firefly_creek_reeds,
    "mc-w04-fungi-arboretum-glow": build_fungi_arboretum_glow,
    "mc-w04-flora-sakura-petal-carpet": build_flora_sakura_petal_carpet,
    "mc-w04-flora-ginkgo-yellow-carpet": build_flora_ginkgo_yellow_carpet,
    "mc-w04-flora-clover-lawn-mat": build_flora_clover_lawn_mat,
    "mc-w04-water-rain-petal-puddle": build_water_rain_petal_puddle,
    "mc-w04-flora-garden-stepstones": build_flora_garden_stepstones,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)

    for item_id, fn in BUILDERS.items():
        canvas = fn(ramps)
        if item_id in DECAL_IDS:
            # Verify zero ink/foot_shadow on walkable decals
            for y in range(canvas.h):
                for x in range(canvas.w):
                    g = canvas.get(x, y)
                    assert g is None or g[0] != "ink", f"Decal {item_id} must have zero ink/foot_shadow!"
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True, check_craft=True)
        total_px = rep.width * rep.height
        trans_ratio = 1.0 - (rep.opaque_pixels / total_px)
        assert rep.ok, f"{item_id} failed verify: {rep.errors}"
        assert rep.dark_outline_ratio == 0.0, f"{item_id} dk={rep.dark_outline_ratio}"
        assert rep.flat_rect_ratio <= 0.05, f"{item_id} fl={rep.flat_rect_ratio:.3f} > 0.05"
        assert rep.unique_colors >= 9, f"{item_id} colors={rep.unique_colors} < 9"
        assert rep.oklab_dl_span >= 42.0, f"{item_id} dL={rep.oklab_dl_span:.1f} < 42"
        if item_id in DECAL_IDS:
            assert trans_ratio >= 0.35, f"Decal {item_id} transparent={trans_ratio:.2%} < 35%"
        print(
            f"[OK] {item_id:34s} {rep.width:2d}x{rep.height:<2d} "
            f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} "
            f"dk={rep.dark_outline_ratio:.2f} fl={rep.flat_rect_ratio:.2f} "
            f"trans={trans_ratio:4.0%}"
        )


if __name__ == "__main__":
    main()
