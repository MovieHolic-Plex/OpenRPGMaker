#!/usr/bin/env python3
"""Generate 5 modular parts (4 transparent upper vendor overlays + 1 courtyard seating snap)
for the cyberpunk_city 2-Layer Modular Neon Yatai Stall Kit (cp-stall2-*).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
OUT_ROOT = Path(
    "/home/main/.t3/userdata/providers/antigravity/1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b"
    "/antigravity-acp/brain/c68b3411-c74f-4228-9fc4-72252a106bff/scratch/wave2b_draw/cp_stall2"
)
PARTS_DIR = OUT_ROOT / "parts"


def new_canvas(w: int, h: int) -> np.ndarray:
    return np.zeros((h, w, 4), dtype=np.uint8)


def px(arr: np.ndarray, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    h, w, _ = arr.shape
    if 0 <= x < w and 0 <= y < h:
        arr[y, x, 0] = rgb[0]
        arr[y, x, 1] = rgb[1]
        arr[y, x, 2] = rgb[2]
        arr[y, x, 3] = 255


def put_row(arr: np.ndarray, y: int, mapping: dict[int, tuple[int, int, int]]) -> None:
    for x, col in mapping.items():
        px(arr, x, y, col)


def _draw_foreground_stool(
    c: np.ndarray,
    pal: LoadedPalette,
    rim_hi: tuple[int, int, int],
    rim_mid: tuple[int, int, int],
    rim_lo: tuple[int, int, int],
    pad_top: tuple[int, int, int],
    pad_shd: tuple[int, int, int],
) -> None:
    """Draw a 3/4 foreground cyberpunk bar stool at x=5..10, y=23..29 with crisp dark contour
    so it pops cleanly in front of the ribbed dark-gunmetal counter apron.
    """
    R = pal.ramps
    put_row(c, 23, {6: rim_mid, 7: rim_hi, 8: rim_hi, 9: rim_mid})
    put_row(
        c,
        24,
        {
            5: rim_hi,
            6: pad_top,
            7: pad_top,
            8: pad_shd,
            9: pad_shd,
            10: rim_lo,
        },
    )
    put_row(
        c,
        25,
        {
            5: rim_mid,
            6: rim_hi,
            7: rim_hi,
            8: rim_mid,
            9: rim_mid,
            10: rim_lo,
        },
    )
    # Chrome column + 1px dark collar shadow under seat
    put_row(c, 26, {6: R["kuro"][1], 7: R["steel"][6], 8: R["steel"][3], 9: R["kuro"][1]})
    put_row(c, 27, {5: R["kuro"][1], 6: R["steel"][5], 7: R["coolwhite"][5], 8: R["steel"][4], 9: R["steel"][2], 10: R["kuro"][1]})
    put_row(c, 28, {6: R["kuro"][1], 7: R["steel"][5], 8: R["steel"][2], 9: R["kuro"][1]})
    put_row(
        c,
        29,
        {
            5: R["ink"][0],
            6: R["steel"][5],
            7: R["steel"][4],
            8: R["steel"][2],
            9: R["ink"][0],
            10: R["ink"][0],
        },
    )


def build_ov_ramen(pal: LoadedPalette) -> np.ndarray:
    """16x32 transparent upper: pink/red neon ramen lantern, steaming noodle boiler + ramen bowl + chopsticks, neon bar stool."""
    R = pal.ramps
    c = new_canvas(16, 32)

    # Mounting hooks (y=2) + Glowing pink/red neon ramen lantern (y=3..7)
    put_row(c, 2, {5: R["steel"][3], 10: R["steel"][2]})
    put_row(
        c,
        3,
        {
            4: R["red"][2],
            5: R["kuro"][1],
            6: R["kuro"][2],
            7: R["kuro"][2],
            8: R["kuro"][1],
            9: R["kuro"][1],
            10: R["kuro"][1],
            11: R["red"][1],
        },
    )
    put_row(
        c,
        4,
        {
            3: R["red"][3],
            4: R["pink"][4],
            5: R["pink"][5],
            6: R["white"][6],
            7: R["pink"][4],
            8: R["pink"][5],
            9: R["white"][6],
            10: R["pink"][4],
            11: R["red"][4],
            12: R["red"][2],
        },
    )
    put_row(
        c,
        5,
        {
            3: R["pink"][4],
            4: R["red"][4],
            5: R["pink"][4],
            6: R["white"][6],
            7: R["yellow"][5],
            8: R["pink"][4],
            9: R["white"][6],
            10: R["red"][4],
            11: R["red"][3],
            12: R["red"][2],
        },
    )
    put_row(
        c,
        6,
        {
            3: R["red"][3],
            4: R["red"][4],
            5: R["pink"][4],
            6: R["pink"][5],
            7: R["red"][4],
            8: R["red"][4],
            9: R["pink"][4],
            10: R["red"][3],
            11: R["red"][2],
            12: R["red"][1],
        },
    )
    put_row(
        c,
        7,
        {
            4: R["red"][1],
            5: R["kuro"][1],
            6: R["kuro"][2],
            7: R["yellow"][5],
            8: R["orange"][4],
            9: R["kuro"][1],
            10: R["kuro"][1],
            11: R["red"][1],
        },
    )

    # Counter-top (y=10..17): steaming stainless noodle boiler (x=2..7) + warm ramen bowl & chopsticks (x=8..14)
    put_row(c, 10, {3: R["white"][5], 5: R["coolwhite"][4], 11: R["white"][5]})
    put_row(
        c,
        11,
        {
            4: R["white"][6],
            6: R["orange"][4],  # noodle strainer basket handle
            10: R["coolwhite"][4],
            13: R["cedar"][6],
            14: R["cedar"][5],  # angled chopsticks tip
        },
    )
    put_row(
        c,
        12,
        {
            2: R["steel"][4],
            3: R["steel"][6],
            4: R["steel"][5],
            5: R["cream"][5],
            6: R["orange"][3],
            7: R["steel"][3],
            9: R["cedar"][5],
            10: R["cedar"][6],
            11: R["cedar"][5],
            12: R["cedar"][6],
        },
    )
    put_row(
        c,
        13,
        {
            2: R["steel"][5],
            3: R["teal"][3],
            4: R["white"][5],
            5: R["steel"][6],
            6: R["steel"][5],
            7: R["steel"][3],
            9: R["white"][6],
            10: R["orange"][4],
            11: R["cream"][5],
            12: R["pink"][5],
            13: R["white"][5],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["steel"][4],
            3: R["steel"][6],
            4: R["steel"][5],
            5: R["steel"][4],
            6: R["steel"][3],
            7: R["steel"][2],
            8: R["white"][5],
            9: R["foliage"][5],
            10: R["cream"][6],
            11: R["orange"][4],
            12: R["white"][6],
            13: R["white"][4],
            14: R["cedar"][4],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["steel"][4],
            3: R["steel"][5],
            4: R["red"][4],
            5: R["steel"][4],
            6: R["steel"][3],
            7: R["steel"][1],
            8: R["red"][3],
            9: R["red"][4],
            10: R["pink"][4],
            11: R["red"][3],
            12: R["red"][2],
            13: R["red"][1],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["steel"][3],
            3: R["steel"][4],
            4: R["steel"][3],
            5: R["steel"][2],
            6: R["steel"][2],
            7: R["kuro"][2],
            9: R["red"][2],
            10: R["kuro"][2],
            11: R["red"][2],
            12: R["kuro"][1],
        },
    )
    # 1px metallic counter contact shadow at y=17 (blends cleanly onto steel[4] counter)
    put_row(
        c,
        17,
        {
            2: R["steel"][2],
            3: R["kuro"][3],
            4: R["kuro"][2],
            5: R["kuro"][2],
            6: R["kuro"][3],
            7: R["steel"][2],
            9: R["steel"][2],
            10: R["kuro"][2],
            11: R["kuro"][2],
            12: R["steel"][2],
        },
    )

    # Foreground sleek neon-trimmed bar stool (y=23..29, x=5..10)
    _draw_foreground_stool(
        c,
        pal,
        rim_hi=R["pink"][5],
        rim_mid=R["pink"][4],
        rim_lo=R["pink"][2],
        pad_top=R["kuro"][3],
        pad_shd=R["kuro"][2],
    )
    return c


def build_ov_cyberware(pal: LoadedPalette) -> np.ndarray:
    """16x32 transparent upper: cyan holo circuit sign, illuminated glass case w/ teal optics & gold chips, armored floor case."""
    R = pal.ramps
    c = new_canvas(16, 32)

    # Holo emitters (y=2) + Glowing cyan holographic circuit sign (y=3..7)
    put_row(c, 2, {4: R["steel"][3], 11: R["steel"][3]})
    put_row(
        c,
        3,
        {
            2: R["teal"][3],
            3: R["glass"][6],
            4: R["teal"][5],
            5: R["teal"][4],
            6: R["glass"][6],
            7: R["teal"][5],
            8: R["teal"][5],
            9: R["glass"][6],
            10: R["teal"][4],
            11: R["teal"][5],
            12: R["glass"][5],
            13: R["teal"][3],
        },
    )
    put_row(
        c,
        4,
        {
            2: R["teal"][4],
            3: R["glass"][1],
            4: R["white"][6],  # left circuit node
            5: R["teal"][4],   # trace to central chip
            6: R["glass"][1],
            7: R["glass"][6],  # central cyber-optic holo core top
            8: R["glass"][6],
            9: R["glass"][1],
            10: R["glass"][1],
            11: R["teal"][5],  # right trace
            12: R["white"][6], # right circuit node
            13: R["teal"][3],
        },
    )
    put_row(
        c,
        5,
        {
            2: R["glass"][6],
            3: R["glass"][1],
            4: R["glass"][1],
            5: R["teal"][5],
            6: R["glass"][6],
            7: R["white"][6],  # bright holo core pupil
            8: R["teal"][4],
            9: R["glass"][6],
            10: R["teal"][5],
            11: R["glass"][1],
            12: R["glass"][1],
            13: R["teal"][4],
        },
    )
    put_row(
        c,
        6,
        {
            2: R["teal"][4],
            3: R["white"][6],  # lower-left node
            4: R["teal"][5],
            5: R["glass"][1],
            6: R["glass"][1],
            7: R["teal"][5],
            8: R["teal"][5],
            9: R["glass"][1],
            10: R["teal"][4],
            11: R["white"][6], # lower-right node
            12: R["glass"][1],
            13: R["teal"][3],
        },
    )
    put_row(
        c,
        7,
        {
            2: R["teal"][2],
            3: R["teal"][4],
            4: R["teal"][4],
            5: R["teal"][3],
            6: R["glass"][5],
            7: R["teal"][4],
            8: R["teal"][4],
            9: R["glass"][5],
            10: R["teal"][3],
            11: R["teal"][4],
            12: R["teal"][3],
            13: R["teal"][2],
        },
    )

    # Counter-top (y=10..17): illuminated glass display case w/ glowing teal cyber-optic lenses (x=2..9) + gold microchips tray (x=10..14)
    put_row(
        c,
        10,
        {
            3: R["glass"][5],
            4: R["glass"][6],
            5: R["glass"][5],
            6: R["glass"][5],
            7: R["glass"][5],
            8: R["glass"][4],
        },
    )
    put_row(
        c,
        11,
        {
            2: R["glass"][5],
            3: R["glass"][6],
            4: R["glass"][2],
            5: R["glass"][1],
            6: R["glass"][2],
            7: R["glass"][1],
            8: R["glass"][2],
            9: R["glass"][4],
        },
    )
    put_row(
        c,
        12,
        {
            2: R["glass"][6],
            3: R["glass"][1],
            4: R["white"][6],
            5: R["teal"][5],
            6: R["glass"][1],
            7: R["white"][6],
            8: R["teal"][5],
            9: R["glass"][4],
            10: R["steel"][4],
            11: R["steel"][5],
            12: R["steel"][4],
            13: R["steel"][4],
            14: R["steel"][3],
        },
    )
    put_row(
        c,
        13,
        {
            2: R["glass"][5],
            3: R["glass"][1],
            4: R["teal"][4],
            5: R["teal"][3],
            6: R["glass"][2],
            7: R["teal"][4],
            8: R["teal"][3],
            9: R["glass"][3],
            10: R["steel"][4],
            11: R["yellow"][5],
            12: R["kuro"][2],
            13: R["yellow"][5],
            14: R["steel"][2],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["glass"][4],
            3: R["glass"][5],
            4: R["glass"][5],
            5: R["glass"][4],
            6: R["glass"][4],
            7: R["glass"][4],
            8: R["glass"][3],
            9: R["steel"][3],
            10: R["steel"][3],
            11: R["orange"][4],
            12: R["teal"][4],
            13: R["orange"][4],
            14: R["steel"][2],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["steel"][4],
            3: R["teal"][5],
            4: R["teal"][4],
            5: R["teal"][5],
            6: R["teal"][4],
            7: R["teal"][5],
            8: R["steel"][3],
            9: R["steel"][2],
            10: R["steel"][3],
            11: R["yellow"][4],
            12: R["kuro"][2],
            13: R["yellow"][5],
            14: R["kuro"][2],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["steel"][3],
            3: R["kuro"][3],
            4: R["kuro"][2],
            5: R["steel"][2],
            6: R["kuro"][2],
            7: R["kuro"][2],
            8: R["kuro"][1],
            9: R["kuro"][1],
            10: R["kuro"][2],
            11: R["steel"][3],
            12: R["steel"][3],
            13: R["steel"][2],
            14: R["kuro"][1],
        },
    )
    put_row(
        c,
        17,
        {
            2: R["steel"][2],
            3: R["kuro"][3],
            4: R["kuro"][2],
            5: R["kuro"][2],
            6: R["kuro"][2],
            7: R["kuro"][3],
            8: R["steel"][2],
            9: R["steel"][2],
            10: R["steel"][2],
            11: R["kuro"][2],
            12: R["kuro"][3],
            13: R["kuro"][2],
            14: R["steel"][2],
        },
    )

    # Foreground compact armored parts case on floor (y=24..30, x=3..12)
    put_row(
        c,
        24,
        {
            4: R["kuro"][1],
            5: R["steel"][5],
            6: R["steel"][6],
            7: R["steel"][5],
            8: R["steel"][5],
            9: R["steel"][4],
            10: R["steel"][4],
            11: R["kuro"][1],
        },
    )
    put_row(
        c,
        25,
        {
            4: R["steel"][5],
            5: R["kuro"][3],
            6: R["steel"][4],
            7: R["kuro"][3],
            8: R["steel"][4],
            9: R["kuro"][3],
            10: R["steel"][3],
            11: R["steel"][2],
        },
    )
    put_row(
        c,
        26,
        {
            4: R["steel"][5],
            5: R["coolwhite"][4],
            6: R["steel"][4],
            7: R["teal"][5],
            8: R["glass"][6],
            9: R["steel"][4],
            10: R["steel"][3],
            11: R["kuro"][2],
        },
    )
    put_row(
        c,
        27,
        {
            4: R["steel"][4],
            5: R["kuro"][2],
            6: R["kuro"][2],
            7: R["steel"][3],
            8: R["steel"][3],
            9: R["kuro"][2],
            10: R["kuro"][1],
            11: R["steel"][3],
        },
    )
    put_row(
        c,
        28,
        {
            4: R["steel"][3],
            5: R["yellow"][5],
            6: R["orange"][4],
            7: R["kuro"][2],
            8: R["kuro"][2],
            9: R["teal"][5],
            10: R["kuro"][1],
            11: R["steel"][2],
        },
    )
    put_row(
        c,
        29,
        {
            4: R["kuro"][2],
            5: R["steel"][2],
            6: R["kuro"][2],
            7: R["kuro"][2],
            8: R["kuro"][1],
            9: R["kuro"][1],
            10: R["steel"][2],
            11: R["kuro"][1],
        },
    )
    put_row(
        c,
        30,
        {
            4: R["ink"][0],
            5: R["ink"][0],
            6: R["ink"][1],
            7: R["ink"][0],
            8: R["ink"][0],
            9: R["ink"][1],
            10: R["ink"][0],
            11: R["ink"][0],
        },
    )
    return c


def build_ov_drinks(pal: LoadedPalette) -> np.ndarray:
    """16x32 transparent upper: yellow/pink neon cocktail sign, chrome tap + teal/magenta/amber synth bottles, chrome stool."""
    R = pal.ramps
    c = new_canvas(16, 32)

    # Hangers (y=2) + Warm yellow/pink neon cocktail sign (y=3..7)
    put_row(c, 2, {4: R["steel"][3], 11: R["steel"][2]})
    put_row(
        c,
        3,
        {
            3: R["pink"][3],
            4: R["pink"][4],
            5: R["pink"][5],
            6: R["pink"][4],
            7: R["pink"][4],
            8: R["pink"][4],
            9: R["yellow"][5],  # cocktail swizzle straw tip poking up!
            10: R["pink"][4],
            11: R["pink"][4],
            12: R["pink"][3],
        },
    )
    put_row(
        c,
        4,
        {
            2: R["pink"][4],
            3: R["kuro"][1],
            4: R["kuro"][1],
            5: R["yellow"][5],  # wide martini glass left rim
            6: R["pink"][5],    # glowing pink neon cocktail fill
            7: R["white"][6],   # drink sparkle
            8: R["pink"][4],
            9: R["yellow"][5],  # wide martini glass right rim
            10: R["kuro"][1],
            11: R["orange"][4], # warm neon spark dot
            12: R["kuro"][1],
            13: R["pink"][3],
        },
    )
    put_row(
        c,
        5,
        {
            2: R["pink"][5],
            3: R["kuro"][1],
            4: R["yellow"][4],  # left neon spark dot
            5: R["kuro"][1],
            6: R["yellow"][5],  # V cone left
            7: R["pink"][5],    # cocktail heart
            8: R["yellow"][5],  # V cone right
            9: R["kuro"][1],
            10: R["kuro"][1],
            11: R["kuro"][1],
            12: R["kuro"][1],
            13: R["pink"][4],
        },
    )
    put_row(
        c,
        6,
        {
            2: R["pink"][4],
            3: R["kuro"][1],
            4: R["kuro"][1],
            5: R["kuro"][1],
            6: R["kuro"][1],
            7: R["yellow"][5],  # martini stem
            8: R["kuro"][1],
            9: R["kuro"][1],
            10: R["pink"][4],
            11: R["kuro"][1],
            12: R["kuro"][1],
            13: R["pink"][3],
        },
    )
    put_row(
        c,
        7,
        {
            3: R["pink"][3],
            4: R["pink"][3],
            5: R["pink"][4],
            6: R["yellow"][5],  # martini foot
            7: R["yellow"][5],
            8: R["yellow"][4],
            9: R["pink"][4],
            10: R["pink"][3],
            11: R["pink"][3],
            12: R["pink"][2],
        },
    )

    # Counter-top (y=10..17): chrome tap dispenser (x=2..5) + 3 distinct glowing bottles:
    #   Teal bottle (x=7..8), Magenta bottle (x=10..11), Amber bottle (x=13..14)
    put_row(c, 10, {3: R["steel"][6], 4: R["steel"][5], 10: R["white"][6]})
    put_row(
        c,
        11,
        {
            2: R["pink"][5],
            3: R["steel"][5],
            4: R["steel"][4],
            5: R["teal"][5],
            7: R["white"][6],   # teal bottle cap
            10: R["pink"][5],   # magenta bottle neck
            11: R["pink"][3],
            13: R["steel"][5],  # amber bottle cap
        },
    )
    put_row(
        c,
        12,
        {
            2: R["steel"][5],
            3: R["coolwhite"][5],
            4: R["steel"][4],
            5: R["steel"][4],
            7: R["teal"][5],
            8: R["teal"][3],
            10: R["white"][6],
            11: R["pink"][4],
            13: R["yellow"][5],
        },
    )
    put_row(
        c,
        13,
        {
            3: R["steel"][6],
            4: R["steel"][3],
            7: R["white"][6],
            8: R["teal"][4],
            10: R["pink"][5],
            11: R["pink"][3],
            13: R["yellow"][5],
            14: R["orange"][4],
        },
    )
    put_row(
        c,
        14,
        {
            3: R["steel"][5],
            4: R["steel"][3],
            7: R["teal"][5],
            8: R["teal"][3],
            10: R["pink"][4],
            11: R["pink"][2],
            13: R["orange"][4],
            14: R["orange"][3],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["steel"][5],
            3: R["steel"][4],
            4: R["steel"][3],
            5: R["steel"][2],
            7: R["teal"][4],
            8: R["teal"][2],
            10: R["pink"][3],
            11: R["pink"][2],
            13: R["orange"][4],
            14: R["orange"][2],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["steel"][3],
            3: R["kuro"][2],
            4: R["kuro"][2],
            5: R["kuro"][1],
            7: R["kuro"][2],
            8: R["teal"][2],
            9: R["kuro"][2],
            10: R["kuro"][2],
            11: R["pink"][2],
            12: R["kuro"][2],
            13: R["kuro"][2],
            14: R["orange"][2],
        },
    )
    put_row(
        c,
        17,
        {
            2: R["steel"][2],
            3: R["kuro"][2],
            4: R["kuro"][2],
            5: R["steel"][2],
            7: R["kuro"][3],
            8: R["kuro"][2],
            9: R["steel"][2],
            10: R["kuro"][3],
            11: R["kuro"][2],
            12: R["steel"][2],
            13: R["kuro"][3],
            14: R["steel"][2],
        },
    )

    # Foreground chrome bar stool (y=23..29, x=5..10)
    _draw_foreground_stool(
        c,
        pal,
        rim_hi=R["coolwhite"][5],
        rim_mid=R["steel"][5],
        rim_lo=R["steel"][3],
        pad_top=R["teal"][4],
        pad_shd=R["teal"][3],
    )
    return c


def build_ov_skewer(pal: LoadedPalette) -> np.ndarray:
    """16x32 transparent upper: orange/red neon yakitori board, sizzling plasma-charcoal skewer grill w/ steam, bar stool."""
    R = pal.ramps
    c = new_canvas(16, 32)

    # Hangers (y=2) + Glowing orange/red neon yakitori menu board (y=3..7)
    put_row(c, 2, {4: R["steel"][3], 11: R["steel"][2]})
    put_row(
        c,
        3,
        {
            2: R["red"][3],
            3: R["orange"][4],
            4: R["orange"][5],
            5: R["orange"][4],
            6: R["red"][4],
            7: R["orange"][5],
            8: R["orange"][4],
            9: R["red"][4],
            10: R["orange"][5],
            11: R["orange"][4],
            12: R["red"][4],
            13: R["red"][2],
        },
    )
    put_row(
        c,
        4,
        {
            2: R["orange"][4],
            3: R["red"][0],
            4: R["yellow"][5],
            5: R["kuro"][1],
            6: R["orange"][5],
            7: R["kuro"][1],
            8: R["yellow"][5],
            9: R["kuro"][1],
            10: R["red"][5],
            11: R["kuro"][1],
            12: R["yellow"][4],
            13: R["red"][3],
        },
    )
    put_row(
        c,
        5,
        {
            2: R["orange"][5],
            3: R["red"][0],
            4: R["orange"][5],
            5: R["kuro"][1],
            6: R["yellow"][5],
            7: R["kuro"][1],
            8: R["orange"][4],
            9: R["kuro"][1],
            10: R["orange"][5],
            11: R["kuro"][1],
            12: R["orange"][4],
            13: R["red"][3],
        },
    )
    put_row(
        c,
        6,
        {
            2: R["red"][4],
            3: R["red"][0],
            4: R["red"][4],
            5: R["kuro"][1],
            6: R["orange"][4],
            7: R["kuro"][1],
            8: R["red"][4],
            9: R["kuro"][1],
            10: R["yellow"][4],
            11: R["kuro"][1],
            12: R["red"][4],
            13: R["red"][2],
        },
    )
    put_row(
        c,
        7,
        {
            2: R["red"][2],
            3: R["red"][4],
            4: R["orange"][4],
            5: R["red"][4],
            6: R["red"][3],
            7: R["orange"][4],
            8: R["red"][4],
            9: R["red"][3],
            10: R["orange"][4],
            11: R["red"][4],
            12: R["red"][3],
            13: R["red"][1],
        },
    )

    # Counter-top (y=10..17): rising steam + plasma-charcoal skewer grill w/ embers & skewered meats + tare jar
    put_row(c, 10, {4: R["white"][5], 7: R["coolwhite"][4], 10: R["white"][5]})
    put_row(c, 11, {5: R["coolwhite"][5], 8: R["white"][6], 11: R["coolwhite"][4]})
    put_row(
        c,
        12,
        {
            2: R["steel"][5],
            3: R["red"][3],
            4: R["floorwood"][3],
            5: R["yellow"][5],
            6: R["floorwood"][3],
            7: R["orange"][5],
            8: R["floorwood"][3],
            9: R["yellow"][5],
            10: R["floorwood"][3],
            11: R["teal"][5],
            12: R["steel"][4],
        },
    )
    put_row(
        c,
        13,
        {
            2: R["steel"][6],
            3: R["orange"][5],
            4: R["cedar"][4],
            5: R["red"][4],
            6: R["cedar"][4],
            7: R["yellow"][5],
            8: R["cedar"][4],
            9: R["orange"][5],
            10: R["cedar"][4],
            11: R["red"][4],
            12: R["steel"][3],
            13: R["red"][4],
            14: R["red"][3],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["steel"][4],
            3: R["steel"][5],
            4: R["cream"][6],
            5: R["steel"][4],
            6: R["cream"][6],
            7: R["steel"][4],
            8: R["cream"][6],
            9: R["steel"][4],
            10: R["cream"][6],
            11: R["steel"][3],
            12: R["steel"][2],
            13: R["aka"][2],
            14: R["aka"][1],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["kuro"][3],
            3: R["steel"][3],
            4: R["kuro"][2],
            5: R["orange"][5],
            6: R["kuro"][2],
            7: R["yellow"][5],
            8: R["kuro"][2],
            9: R["orange"][5],
            10: R["kuro"][2],
            11: R["teal"][4],
            12: R["kuro"][1],
            13: R["aka"][3],
            14: R["aka"][1],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["steel"][3],
            3: R["kuro"][2],
            4: R["steel"][2],
            5: R["kuro"][2],
            6: R["kuro"][2],
            7: R["steel"][2],
            8: R["kuro"][2],
            9: R["kuro"][1],
            10: R["steel"][2],
            11: R["kuro"][1],
            12: R["steel"][2],
            13: R["kuro"][2],
            14: R["kuro"][1],
        },
    )
    put_row(
        c,
        17,
        {
            2: R["steel"][2],
            3: R["kuro"][3],
            4: R["kuro"][2],
            5: R["kuro"][2],
            6: R["kuro"][3],
            7: R["kuro"][2],
            8: R["kuro"][2],
            9: R["kuro"][3],
            10: R["kuro"][2],
            11: R["kuro"][2],
            12: R["kuro"][3],
            13: R["kuro"][2],
            14: R["steel"][2],
        },
    )

    # Foreground neon-orange/chrome bar stool (y=23..29, x=5..10)
    _draw_foreground_stool(
        c,
        pal,
        rim_hi=R["orange"][5],
        rim_mid=R["orange"][4],
        rim_lo=R["red"][3],
        pad_top=R["kuro"][3],
        pad_shd=R["kuro"][2],
    )
    return c


def _draw_courtyard_stool(
    c: np.ndarray,
    pal: LoadedPalette,
    x_left: int,
    y_seat: int,
) -> None:
    """Draw a compact 6px-wide (x_left .. x_left+5) 3/4 chrome-and-pink cyberpunk bar stool."""
    R = pal.ramps
    x0 = x_left
    # Crisp dark-indigo ground drop shadow (ink[0], NO #000000)
    for sx in range(x0 + 1, x0 + 6):
        px(c, sx, y_seat + 10, R["ink"][0])
    for sx in range(x0 + 1, x0 + 5):
        px(c, sx, y_seat + 11, R["ink"][0])

    # Chrome disc base (y_seat + 9..10)
    put_row(
        c,
        y_seat + 9,
        {
            x0 + 1: R["steel"][5],
            x0 + 2: R["coolwhite"][4],
            x0 + 3: R["steel"][4],
            x0 + 4: R["steel"][2],
        },
    )
    put_row(
        c,
        y_seat + 10,
        {
            x0 + 2: R["steel"][4],
            x0 + 3: R["steel"][2],
        },
    )

    # Chrome column (y_seat + 4..8)
    for dy in range(4, 9):
        px(c, x0 + 2, y_seat + dy, R["steel"][6])
        px(c, x0 + 3, y_seat + dy, R["steel"][3])

    # Chrome footrest ring (y_seat + 6..7)
    put_row(
        c,
        y_seat + 6,
        {
            x0 + 1: R["steel"][5],
            x0 + 4: R["steel"][2],
        },
    )
    put_row(
        c,
        y_seat + 7,
        {
            x0 + 1: R["steel"][4],
            x0 + 2: R["coolwhite"][5],
            x0 + 3: R["steel"][5],
            x0 + 4: R["steel"][3],
        },
    )

    # 3/4 Elliptical chrome-and-pink seat (y_seat .. y_seat+3)
    put_row(
        c,
        y_seat,
        {
            x0 + 1: R["pink"][4],
            x0 + 2: R["pink"][5],
            x0 + 3: R["pink"][5],
            x0 + 4: R["pink"][3],
        },
    )
    put_row(
        c,
        y_seat + 1,
        {
            x0: R["pink"][5],
            x0 + 1: R["steel"][4],
            x0 + 2: R["kuro"][3],
            x0 + 3: R["kuro"][2],
            x0 + 4: R["kuro"][2],
            x0 + 5: R["pink"][3],
        },
    )
    put_row(
        c,
        y_seat + 2,
        {
            x0: R["pink"][3],
            x0 + 1: R["pink"][5],
            x0 + 2: R["pink"][5],
            x0 + 3: R["pink"][4],
            x0 + 4: R["pink"][3],
            x0 + 5: R["pink"][2],
        },
    )
    put_row(
        c,
        y_seat + 3,
        {
            x0 + 1: R["steel"][5],
            x0 + 2: R["coolwhite"][4],
            x0 + 3: R["steel"][4],
            x0 + 4: R["steel"][2],
        },
    )


def build_seat_table(pal: LoadedPalette) -> np.ndarray:
    """32x32 lower courtyard snap: 3/4 neon-rimmed dark-steel oil-drum table w/ glowing noodle bowl & synth cans,
    flanked by 2 compact chrome-and-pink cyberpunk bar stools (x=3..28, y=5..28) + crisp ink[0] ground shadow.
    """
    R = pal.ramps
    c = new_canvas(32, 32)

    # 1. Flanking compact chrome-and-pink stools: left at x=3..8 (y=13..24), right at x=23..28 (y=13..24)
    _draw_courtyard_stool(c, pal, x_left=3, y_seat=13)
    _draw_courtyard_stool(c, pal, x_left=23, y_seat=13)

    # 2. Central Oil-Drum Table Ground Drop Shadow (y=24..28, shifted +1px down-right in crisp ink[0])
    shadow_spans = {
        24: (10, 22),
        25: (10, 23),
        26: (10, 23),
        27: (11, 22),
        28: (13, 20),
    }
    for sy, (x0, x1) in shadow_spans.items():
        for sx in range(x0, x1 + 1):
            px(c, sx, sy, R["ink"][0])

    # 3. Dark-steel cylindrical 55-gal oil-drum barrel body (x=10..21, 12px wide, y=12..26)
    barrel_shade = {
        10: R["kuro"][2],
        11: R["steel"][2],
        12: R["steel"][3],
        13: R["steel"][4],  # NW specular cylinder core
        14: R["steel"][4],
        15: R["steel"][3],
        16: R["kuro"][3],
        17: R["kuro"][2],
        18: R["kuro"][2],
        19: R["kuro"][1],
        20: R["kuro"][1],
        21: R["steel"][1],  # subtle right-edge bounce light
    }
    rib_hi = {
        10: R["steel"][3],
        11: R["teal"][3],
        12: R["steel"][5],
        13: R["coolwhite"][4],
        14: R["steel"][5],
        15: R["steel"][4],
        16: R["steel"][4],
        17: R["steel"][3],
        18: R["kuro"][3],
        19: R["kuro"][2],
        20: R["kuro"][2],
        21: R["steel"][2],
    }
    rib_lo = {
        10: R["kuro"][1],
        11: R["kuro"][1],
        12: R["kuro"][2],
        13: R["steel"][2],
        14: R["steel"][2],
        15: R["kuro"][2],
        16: R["kuro"][1],
        17: R["kuro"][1],
        18: R["kuro"][1],
        19: R["ink"][1],
        20: R["ink"][1],
        21: R["kuro"][1],
    }

    # 3/4 cylindrical sag across x=10..21
    sag = {10: 0, 11: 1, 12: 1, 13: 2, 14: 2, 15: 2, 16: 2, 17: 2, 18: 2, 19: 1, 20: 1, 21: 0}

    for bx in range(10, 22):
        s = sag[bx]
        y_top = 12
        y_bot = 24 + s
        for by in range(y_top, y_bot + 1):
            px(c, bx, by, barrel_shade[bx])

        # Under-rim cyan glow spill on top of barrel cylinder
        px(c, bx, 12 + (1 if s >= 1 else 0), R["teal"][1] if bx <= 16 else R["kuro"][1])

        # Stamped oil-drum corrugation rib #1
        px(c, bx, 15 + s, rib_hi[bx])
        px(c, bx, 16 + s, rib_lo[bx])

        # Stamped oil-drum corrugation rib #2
        px(c, bx, 19 + s, rib_hi[bx])
        px(c, bx, 20 + s, rib_lo[bx])

        # Rolled bottom steel chime rim
        px(c, bx, y_bot - 1, rib_hi[bx])
        px(c, bx, y_bot, R["kuro"][1] if bx >= 17 else R["steel"][2])

    # Cyberpunk industrial hazard decal + glowing diagnostic LED between drum ribs
    px(c, 13, 19, R["yellow"][4])
    px(c, 14, 19, R["orange"][4])
    px(c, 15, 19, R["yellow"][3])
    px(c, 18, 19, R["teal"][4])

    # 4. 3/4 Round White/Steel Tabletop + Glowing Cyan Ring around Drum Rim (x=9..22, y=5..13)
    table_rows = {
        5: (13, 18),
        6: (11, 20),
        7: (10, 21),
        8: (9, 22),
        9: (9, 22),
        10: (10, 21),
        11: (11, 20),
        12: (13, 18),
    }
    for ty, (x0, x1) in table_rows.items():
        for tx in range(x0, x1 + 1):
            is_edge = (
                ty in (5, 12)
                or tx in (x0, x1)
                or (ty in (6, 11) and tx in (x0 + 1, x1 - 1))
            )
            if is_edge:
                if ty <= 8 and tx <= 16:
                    col = R["glass"][6]
                elif ty >= 11:
                    col = R["teal"][5]
                else:
                    col = R["teal"][4]
                px(c, tx, ty, col)
            else:
                d = (tx - 13) + (ty - 7)
                if d <= 0:
                    col = R["white"][6]
                elif d <= 3:
                    col = R["coolwhite"][5]
                elif d <= 6:
                    col = R["coolwhite"][4]
                else:
                    col = R["coolwhite"][3]
                px(c, tx, ty, col)

    # Front glowing cyan neon under-bevel wrapping the drum rim (y=11..13)
    for tx in range(13, 19):
        px(c, tx, 13, R["teal"][4] if tx <= 16 else R["teal"][3])
    for tx in (11, 12):
        px(c, tx, 12, R["teal"][4])
    for tx in (19, 20):
        px(c, tx, 12, R["teal"][3])
    px(c, 10, 11, R["teal"][4])
    px(c, 21, 11, R["teal"][3])

    # 5. Props on Tabletop: Glowing neon noodle bowl (x=11..15, y=7..10) & 2 synth-drink cans (x=17..20, y=6..10)
    for tx in range(12, 16):
        px(c, tx, 10, R["coolwhite"][1])
    put_row(c, 7, {12: R["white"][6], 13: R["orange"][4], 14: R["yellow"][5], 15: R["cedar"][5]})
    put_row(c, 8, {11: R["pink"][5], 12: R["yellow"][5], 13: R["cream"][6], 14: R["pink"][4], 15: R["pink"][4]})
    put_row(c, 9, {12: R["pink"][4], 13: R["red"][4], 14: R["pink"][3]})

    # Synth-drink can #1 (magenta-pink can at x=17..18, y=6..9)
    put_row(c, 6, {17: R["white"][6], 18: R["steel"][5]})
    put_row(c, 7, {17: R["pink"][5], 18: R["pink"][3]})
    put_row(c, 8, {17: R["pink"][4], 18: R["pink"][2]})
    put_row(c, 9, {17: R["coolwhite"][1], 18: R["coolwhite"][1]})

    # Synth-drink can #2 (cyan-gold can at x=19..20, y=7..10)
    put_row(c, 7, {19: R["white"][6], 20: R["steel"][5]})
    put_row(c, 8, {19: R["teal"][5], 20: R["teal"][3]})
    put_row(c, 9, {19: R["yellow"][5], 20: R["orange"][4]})
    put_row(c, 10, {19: R["coolwhite"][2]})

    return c


def build_mock_metallic_bay(pal: LoadedPalette) -> np.ndarray:
    """Mock 16x32 metallic yatai bay-m backdrop matching cp-stall2-bay-m coordinates."""
    R = pal.ramps
    b = new_canvas(16, 32)
    for x in range(16):
        phase = x % 4
        px(b, x, 0, R["kuro"][0])
        px(b, x, 1, R["teal"][0] if phase in (1, 2) else R["kuro"][1])
        px(b, x, 2, R["kuro"][1])
        for y in range(3, 14):
            if y == 7:
                col = R["kawara"][2]
            elif y in (8, 13):
                col = R["kuro"][1]
            elif y >= 11:
                col = R["asphalt"][1]
            else:
                col = R["kawara"][0]
            px(b, x, y, col)
        # Flat brushed metallic counter (y=14..17) + bright counter lip (y=18)
        px(b, x, 14, R["kuro"][2])
        px(b, x, 15, R["steel"][5])
        px(b, x, 16, R["steel"][5])
        px(b, x, 17, R["steel"][4])
        px(b, x, 18, R["steel"][6])
        # Under-lip cyan LED strip (y=19..20) + ribbed dark gunmetal front panel (y=21..28) + kickplate (y=29..31)
        px(b, x, 19, R["teal"][5] if phase == 2 else (R["teal"][3] if phase == 1 else R["teal"][4]))
        px(b, x, 20, R["teal"][2] if phase == 2 else R["teal"][1])
        px(b, x, 21, R["kawara"][3])
        for y in range(22, 27):
            if phase == 1:
                col = R["kuro"][1]
            elif phase == 2:
                col = R["steel"][3] if y <= 24 else R["kawara"][3]
            else:
                col = R["kawara"][2] if y <= 24 else R["kawara"][1]
            px(b, x, y, col)
        px(b, x, 27, R["steel"][3] if phase == 2 else R["kawara"][2])
        px(b, x, 28, R["kuro"][1])
        px(b, x, 29, R["steel"][1] if phase == 2 else R["asphalt"][1])
        px(b, x, 30, R["asphalt"][0])
        px(b, x, 31, R["kuro"][0])
    return b


def build_courtyard_ground(w: int, h: int, pal: LoadedPalette) -> np.ndarray:
    """Cyberpunk tiled courtyard asphalt ground backdrop for previewing seat-table."""
    R = pal.ramps
    g = new_canvas(w, h)
    for y in range(h):
        for x in range(w):
            if x % 16 == 0 or y % 16 == 0:
                col = R["asphalt"][0]
            elif (x + y) % 7 == 0:
                col = R["tarmac"][1]
            else:
                col = R["asphalt"][1]
            px(g, x, y, col)
    return g


def alpha_over(dst: np.ndarray, src: np.ndarray, ox: int, oy: int) -> None:
    sh, sw, _ = src.shape
    for y in range(sh):
        for x in range(sw):
            if src[y, x, 3] == 255:
                dst[oy + y, ox + x] = src[y, x]


def render_preview_4x(
    overlays: list[tuple[str, np.ndarray]],
    seat_table: np.ndarray,
    pal: LoadedPalette,
    out_path: Path,
) -> None:
    """Render 4x preview showing:
    - Top band: all 4 overlays composited on mock metallic bay-m backdrop + cp-stall2-seat-table side by side
    - Bottom band: raw transparent parts over subtle dark checkerboard to verify clean alpha bounds
    """
    R = pal.ramps
    pad = 4
    gap = 4
    stage_w = pad + 4 * (16 + gap) + 32 + pad
    stage_h = pad + 32 + 6 + 32 + pad
    stage = new_canvas(stage_w, stage_h)
    stage[:, :, 0] = R["kuro"][0][0]
    stage[:, :, 1] = R["kuro"][0][1]
    stage[:, :, 2] = R["kuro"][0][2]
    stage[:, :, 3] = 255

    mock_bay = build_mock_metallic_bay(pal)
    courtyard_bg = build_courtyard_ground(32, 32, pal)

    def fill_checker(ox: int, oy: int, w: int, h: int) -> None:
        for y in range(h):
            for x in range(w):
                c_chk = R["asphalt"][2] if ((x // 2) + (y // 2)) % 2 == 0 else R["asphalt"][1]
                px(stage, ox + x, oy + y, c_chk)

    cx = pad
    top_y = pad
    raw_y = pad + 32 + 6

    for _, ov_arr in overlays:
        alpha_over(stage, mock_bay, cx, top_y)
        alpha_over(stage, ov_arr, cx, top_y)

        fill_checker(cx, raw_y, 16, 32)
        alpha_over(stage, ov_arr, cx, raw_y)
        cx += 16 + gap

    alpha_over(stage, courtyard_bg, cx, top_y)
    alpha_over(stage, seat_table, cx, top_y)

    fill_checker(cx, raw_y, 32, 32)
    alpha_over(stage, seat_table, cx, raw_y)

    im_1x = Image.fromarray(stage, mode="RGBA")
    im_4x = im_1x.resize((stage_w * 4, stage_h * 4), resample=Image.Resampling.NEAREST)
    im_4x.save(out_path)


def check_overlay_alignment(name: str, arr: np.ndarray) -> None:
    alpha = arr[:, :, 3]
    assert arr.shape == (32, 16, 4), f"{name}: wrong shape {arr.shape}"
    assert int(alpha[:, 0].sum()) == 0 and int(alpha[:, 15].sum()) == 0, f"{name}: spilled onto x=0 or x=15!"
    assert int(alpha[0:2, :].sum()) == 0, f"{name}: y=0..1 must be empty!"
    assert int(alpha[18, :].sum()) == 0, f"{name}: y=18 counter lip must stay uncovered!"
    assert int(alpha[19:23, :].sum()) == 0, f"{name}: y=19..22 counter front must stay uncovered!"
    assert int(alpha[17, :].sum()) > 0, f"{name}: missing 1px contact shadow at y=17!"


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    overlays = [
        ("cp-stall2-ov-ramen", build_ov_ramen(pal)),
        ("cp-stall2-ov-cyberware", build_ov_cyberware(pal)),
        ("cp-stall2-ov-drinks", build_ov_drinks(pal)),
        ("cp-stall2-ov-skewer", build_ov_skewer(pal)),
    ]
    for name, arr in overlays:
        check_overlay_alignment(name, arr)

    seat_table = build_seat_table(pal)
    st_alpha = seat_table[:, :, 3]
    ys, xs = np.where(st_alpha == 255)
    assert int(xs.min()) >= 3 and int(xs.max()) <= 28, f"seat-table x bounds {xs.min()}..{xs.max()} outside 3..28"
    assert int(ys.min()) >= 5 and int(ys.max()) <= 28, f"seat-table y bounds {ys.min()}..{ys.max()} outside 5..28"

    all_parts = overlays + [("cp-stall2-seat-table", seat_table)]
    print(f"Loaded palette '{pal.name}' ({len(pal.allowed_rgb)} unique locked colors)")
    print("-" * 100)

    all_ok = True
    for name, arr in all_parts:
        out_png = PARTS_DIR / f"{name}.png"
        im = Image.fromarray(arr, mode="RGBA")
        im.save(out_png)
        rep = verify_part_image(out_png, pal)
        sha = pixel_sha256(im)[:12]
        a_ys, a_xs = np.where(arr[:, :, 3] == 255)
        bbox = f"x={int(a_xs.min())}..{int(a_xs.max())}, y={int(a_ys.min())}..{int(a_ys.max())}"
        print(
            f"{name:24s} | ok={str(rep.ok):5s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:3d} | cols={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pure_black={rep.pure_black_pixels} "
            f"dark0={rep.interior_dark0_ratio:.3f} | {bbox:18s} | sha={sha}"
        )
        if not rep.ok:
            print("  ERRORS:", rep.errors)
            all_ok = False

    preview_path = OUT_ROOT / "preview_b_4x.png"
    render_preview_4x(overlays, seat_table, pal, preview_path)
    print("-" * 100)
    print(f"Preview written to: {preview_path}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
