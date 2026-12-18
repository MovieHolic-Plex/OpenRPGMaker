import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def draw_ribbon_spools() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows under triangular feet and low hanging ribbon tips
    left_shadow = [
        (0, 23, 1), (1, 23, 0), (2, 23, 0),
        (1, 24, 1), (2, 24, 0), (3, 24, 0),
        (1, 25, 1), (2, 25, 0), (3, 25, 0), (4, 25, 1),
        (2, 26, 1), (3, 26, 0), (4, 26, 0), (5, 26, 1),
        (2, 27, 1), (3, 27, 0), (4, 27, 0), (5, 27, 1),
        (2, 28, 1), (3, 28, 0), (4, 28, 0), (5, 28, 0),
        (2, 29, 1), (3, 29, 0), (4, 29, 0), (5, 29, 1),
    ]
    for sx, sy, si in left_shadow:
        put(img, sx, sy, asphalt[si])

    right_shadow = [
        (29, 23, 0), (30, 23, 0), (31, 23, 1),
        (28, 24, 0), (29, 24, 0), (30, 24, 0), (31, 24, 1),
        (27, 25, 1), (28, 25, 0), (29, 25, 0), (30, 25, 1),
        (27, 26, 1), (28, 26, 0), (29, 26, 0), (30, 26, 1),
        (27, 27, 0), (28, 27, 0), (29, 27, 0), (30, 27, 1),
        (27, 28, 0), (28, 28, 0), (29, 28, 0), (30, 28, 1),
        (26, 29, 1), (27, 29, 0), (28, 29, 0), (29, 29, 1),
    ]
    for sx, sy, si in right_shadow:
        put(img, sx, sy, asphalt[si])

    # Drop shadows beneath each ribbon's swallowtail end
    for sx, si in [(6, 1), (7, 0), (8, 0), (9, 1)]:
        put(img, sx, 29, asphalt[si])
    for sx, si in [(14, 1), (15, 0), (16, 0), (17, 1)]:
        put(img, sx, 30, asphalt[si])
    for sx, si in [(22, 1), (23, 0), (24, 0), (25, 1)]:
        put(img, sx, 28, asphalt[si])

    # 2. Triangular wooden A-frame feet (3/4 view: back corner at y=22, front corner at y=28)
    # Left foot (x=0..4, y=8..28)
    hspan(img, 1, 3, 8, wood[0])
    put(img, 1, 9, wood[0])
    put(img, 2, 9, wood[6])
    put(img, 3, 9, wood[5])
    put(img, 4, 9, wood[0])
    for y in (10, 11):
        put(img, 1, y, wood[0])
        put(img, 2, y, wood[5])
        put(img, 3, y, wood[4])
        put(img, 4, y, wood[0])
    put(img, 0, 12, wood[0])
    put(img, 1, 12, wood[4])
    put(img, 2, 12, wood[3])
    put(img, 3, 12, wood[5])
    put(img, 4, 12, wood[0])

    for y in (13, 14):
        put(img, 0, y, wood[0])
        put(img, 1, y, wood[4])
        put(img, 2, y, wood[0])
        put(img, 3, y, wood[6])
        put(img, 4, y, wood[0])
    for y in range(15, 21):
        put(img, 0, y, wood[0])
        put(img, 1, y, wood[3])
        put(img, 2, y, wood[0] if y == 15 else wood[1])  # recessed A-frame hollow
        put(img, 3, y, wood[5])
        put(img, 4, y, wood[0])

    # Left diagonal base rail connecting back leg (y=22) to front leg (y=28)
    left_base_rows = {
        21: [(0, 0), (1, 3), (2, 0), (3, 5), (4, 0)],
        22: [(0, 0), (1, 4), (2, 5), (3, 5), (4, 0)],
        23: [(0, 0), (1, 0), (2, 4), (3, 5), (4, 0)],
        24: [(1, 0), (2, 3), (3, 5), (4, 0)],
        25: [(1, 0), (2, 2), (3, 4), (4, 0)],
        26: [(2, 0), (3, 4), (4, 0)],
        27: [(2, 0), (3, 3), (4, 0)],
        28: [(2, 0), (3, 0), (4, 0)],
    }
    for y, cols in left_base_rows.items():
        for x, ci in cols:
            put(img, x, y, wood[ci])

    # Right foot (x=27..31, y=8..28) shaded darker for top-left lighting
    hspan(img, 28, 30, 8, wood[0])
    put(img, 27, 9, wood[0])
    put(img, 28, 9, wood[5])
    put(img, 29, 9, wood[4])
    put(img, 30, 9, wood[0])
    for y in (10, 11):
        put(img, 27, y, wood[0])
        put(img, 28, y, wood[4])
        put(img, 29, y, wood[3])
        put(img, 30, y, wood[0])
    put(img, 27, 12, wood[0])
    put(img, 28, 12, wood[4])
    put(img, 29, 12, wood[2])
    put(img, 30, 12, wood[3])
    put(img, 31, 12, wood[0])

    for y in (13, 14):
        put(img, 27, y, wood[0])
        put(img, 28, y, wood[4])
        put(img, 29, y, wood[0])
        put(img, 30, y, wood[2])
        put(img, 31, y, wood[0])
    for y in range(15, 21):
        put(img, 27, y, wood[0])
        put(img, 28, y, wood[4])
        put(img, 29, y, wood[0] if y == 15 else wood[1])
        put(img, 30, y, wood[2])
        put(img, 31, y, wood[0])

    right_base_rows = {
        21: [(27, 0), (28, 4), (29, 0), (30, 2), (31, 0)],
        22: [(27, 0), (28, 4), (29, 4), (30, 3), (31, 0)],
        23: [(27, 0), (28, 4), (29, 2), (30, 0), (31, 0)],
        24: [(27, 0), (28, 3), (29, 2), (30, 0)],
        25: [(27, 0), (28, 3), (29, 1), (30, 0)],
        26: [(27, 0), (28, 3), (29, 0)],
        27: [(27, 0), (28, 2), (29, 0)],
        28: [(27, 0), (28, 0), (29, 0)],
    }
    for y, cols in right_base_rows.items():
        for x, ci in cols:
            put(img, x, y, wood[ci])

    # 3. Shared horizontal steel axle (y=9..11, protruding end caps + inter-spool bridges)
    draw.rectangle([0, 9, 31, 11], fill=steel[0])
    put(img, 1, 10, steel[5])
    for x in range(3, 29):
        put(img, x, 10, steel[5] if x < 16 else steel[4])
    put(img, 30, 10, steel[3])
    # Restore front-facing vertical wood frame post edges around axle bearing
    put(img, 2, 10, wood[5])
    put(img, 29, 10, wood[3])

    # 4. Three fat wooden spools (cedar flanges) on the shared axle
    # Spool x spans: [4..11], [12..19], [20..27]
    spool_specs = [
        (4, PAL["red"], 28),
        (12, PAL["blue"], 29),
        (20, PAL["yellow"], 27),
    ]

    flange_left_shades = {
        2: 0, 3: 5, 4: 6, 5: 6, 6: 6, 7: 5, 8: 5,
        9: 4, 10: 4, 11: 3, 12: 3, 13: 2, 14: 2, 15: 1, 16: 1, 17: 0,
    }
    flange_right_shades = {
        2: 0, 3: 4, 4: 5, 5: 5, 6: 5, 7: 4, 8: 4,
        9: 3, 10: 3, 11: 2, 12: 2, 13: 2, 14: 1, 15: 1, 16: 1, 17: 0,
    }

    for sx, _, _ in spool_specs:
        # Left circular wooden flange (sx..sx+1)
        for y in range(4, 16):
            if y not in (9, 10, 11):
                put(img, sx, y, cedar[0])
        for y, ci in flange_left_shades.items():
            put(img, sx + 1, y, cedar[ci])

        # Right circular wooden flange (sx+6..sx+7)
        for y, ci in flange_right_shades.items():
            put(img, sx + 6, y, cedar[ci])
        for y in range(4, 16):
            if y not in (9, 10, 11):
                put(img, sx + 7, y, cedar[0])

    # Re-emphasize visible steel axle in the gaps between spools & feet
    for ax in (3, 4, 11, 12, 19, 20, 27, 28):
        put(img, ax, 9, steel[0])
        put(img, ax, 10, steel[5] if ax < 16 else steel[4])
        put(img, ax, 11, steel[0])

    # 5. Horizontal near bar across the front legs (x=3..28, y=18..21)
    hspan(img, 4, 27, 18, wood[0])
    for x in range(3, 29):
        put(img, x, 19, wood[6] if x < 14 else (wood[5] if x < 23 else wood[4]))
        put(img, x, 20, wood[4] if x < 16 else wood[3])
    hspan(img, 4, 27, 21, wood[0])
    put(img, 2, 19, wood[0])
    put(img, 2, 20, wood[0])
    put(img, 29, 19, wood[0])
    put(img, 29, 20, wood[0])

    # 6. Fat ribbon windings & separate ribbon ends draping over the near bar
    for sx, ramp, tail_y in spool_specs:
        c0 = sx + 2  # 4px fat ribbon core: c0..c0+3

        # Fat cylinder wound on spool (top plane y=3..8, front curve y=9..12)
        hspan(img, c0, c0 + 3, 3, ramp[0])
        roll_rows = {
            4: [4, 5, 4, 3],
            5: [5, 5, 5, 4],
            6: [4, 5, 5, 4],
            7: [4, 4, 4, 3],
            8: [3, 4, 4, 3],
            9: [3, 3, 3, 2],
            10: [3, 3, 3, 2],
            11: [2, 3, 2, 2],
            12: [2, 2, 2, 1],
            13: [1, 2, 2, 1],  # slight shadow crease where ribbon pulls forward
            14: [3, 4, 3, 2],  # angled bridge sloping forward toward near bar
            15: [4, 4, 4, 3],
        }
        for y, shades in roll_rows.items():
            for dx, si in enumerate(shades):
                put(img, c0 + dx, y, ramp[si])

        # Ribbon emerging forward from spool flanges onto near bar (6px wide with dark ramp[0] edges)
        drape_bridge = {
            16: [4, 5, 4, 3],
            17: [3, 4, 4, 3],
            18: [5, 5, 5, 4],  # bright top bend right over the near bar
            19: [4, 5, 4, 3],
            20: [3, 3, 3, 2],  # front curve of near bar
            21: [2, 2, 2, 1],  # tuck under near bar
        }
        for y, shades in drape_bridge.items():
            put(img, c0 - 1, y, ramp[0])
            for dx, si in enumerate(shades):
                put(img, c0 + dx, y, ramp[si])
            put(img, c0 + 4, y, ramp[0])

        # Hanging vertical ribbon end below near bar down to swallowtail V-notch
        for y in range(22, tail_y - 2):
            put(img, c0 - 1, y, ramp[0])
            shades = [4, 4, 3, 2] if y == 23 else [3, 3, 2, 2]
            for dx, si in enumerate(shades):
                put(img, c0 + dx, y, ramp[si])
            put(img, c0 + 4, y, ramp[0])

        # Swallowtail V-notched ribbon tip
        vy = tail_y - 2
        put(img, c0 - 1, vy, ramp[0])
        put(img, c0, vy, ramp[3])
        put(img, c0 + 1, vy, ramp[0])
        put(img, c0 + 2, vy, ramp[0])
        put(img, c0 + 3, vy, ramp[2])
        put(img, c0 + 4, vy, ramp[0])

        put(img, c0 - 1, tail_y - 1, ramp[0])
        put(img, c0, tail_y - 1, ramp[3])
        put(img, c0 + 3, tail_y - 1, ramp[2])
        put(img, c0 + 4, tail_y - 1, ramp[0])

        put(img, c0, tail_y, ramp[0])
        put(img, c0 + 3, tail_y, ramp[0])

    return img


def draw_copper_nesting_pans() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    copper = PAL["orange"]
    brass = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on the ground under lowest bowl and projecting loop handles
    for x in range(10, 22):
        put(img, x, 15, asphalt[0])
    for x in (8, 9, 22, 23):
        put(img, x, 15, asphalt[1])
    for x in (8, 9, 22, 23):
        put(img, x, 14, asphalt[0])
    for x in (6, 7, 24, 25):
        put(img, x, 13, asphalt[1])
    for x in (1, 2, 3, 28, 29, 30):
        put(img, x, 14, asphalt[1])

    # Helper shading functions for copper rims and exterior walls (top-left lighting)
    def rim_shade(x: int) -> tuple[int, int, int, int]:
        if x <= 14:
            return copper[5]
        if x <= 19:
            return copper[4]
        if x <= 23:
            return copper[3]
        return copper[2]

    def wall_shade(x: int) -> tuple[int, int, int, int]:
        if x <= 11:
            return copper[4]
        if x <= 16:
            return copper[3]
        if x <= 20:
            return copper[2]
        return copper[1]

    # Hammered concave copper interior (shaded darker near top-left inner overhang, bright gleaming facets center-right)
    specular_glints = {(16, 2), (19, 2), (18, 4), (21, 3), (14, 3)}

    def interior_shade(x: int, y: int) -> tuple[int, int, int, int]:
        if (x, y) in specular_glints:
            return brass[5]
        if x <= 9:
            base = 2
        elif x <= 12:
            base = 3
        elif x <= 16:
            base = 4
        elif x <= 21:
            base = 5
        else:
            base = 4
        facet = ((x * 3 + y * 5) % 3) - 1
        idx = max(2, min(5, base + (0 if facet == 0 else (1 if facet > 0 and base < 5 else (-1 if facet < 0 else 0)))))
        return copper[idx]

    # 2. Three nested elliptical copper basins across x = 5..26 (dx = 0..10 from outer edge)
    for x in range(5, 27):
        dx = min(x - 5, 26 - x)
        is_left = x < 16

        if dx >= 6:
            # Center broad crown (x=11..20)
            put(img, x, 0, copper[0])
            for y in range(1, 6):
                put(img, x, y, interior_shade(x, y))
            put(img, x, 6, rim_shade(x))        # Top basin (#3) front rolled rim
            put(img, x, 7, wall_shade(x))       # Top basin (#3) exterior band
            put(img, x, 8, copper[0])           # Nesting shadow crease (#3 in #2)
            put(img, x, 9, rim_shade(x))        # Middle basin (#2) front rolled rim
            put(img, x, 10, wall_shade(x))      # Middle basin (#2) exterior band
            put(img, x, 11, copper[0])          # Nesting shadow crease (#2 in #1)
            put(img, x, 12, rim_shade(x))       # Lowest basin (#1) front rolled rim
            put(img, x, 13, wall_shade(x))      # Lowest basin (#1) curved belly
            put(img, x, 14, copper[0])          # Lowest basin (#1) bottom outline

        elif dx == 5:
            # x = 10, 21
            put(img, x, 1, copper[0])
            for y in range(2, 5):
                put(img, x, y, interior_shade(x, y))
            put(img, x, 5, rim_shade(x))
            put(img, x, 6, wall_shade(x))
            put(img, x, 7, copper[0])
            put(img, x, 8, rim_shade(x))
            put(img, x, 9, wall_shade(x))
            put(img, x, 10, copper[0])
            put(img, x, 11, rim_shade(x))
            put(img, x, 12, wall_shade(x))
            put(img, x, 13, copper[2] if is_left else copper[1])
            put(img, x, 14, copper[0])

        elif dx == 4:
            # x = 9, 22
            put(img, x, 1, copper[0])
            for y in range(2, 5):
                put(img, x, y, interior_shade(x, y))
            put(img, x, 5, rim_shade(x))
            put(img, x, 6, wall_shade(x))
            put(img, x, 7, copper[0])
            put(img, x, 8, rim_shade(x))
            put(img, x, 9, wall_shade(x))
            put(img, x, 10, copper[0])
            put(img, x, 11, rim_shade(x))
            put(img, x, 12, wall_shade(x))
            put(img, x, 13, copper[0])

        elif dx == 3:
            # x = 8, 23
            put(img, x, 2, copper[0])
            put(img, x, 3, interior_shade(x, 3))
            put(img, x, 4, rim_shade(x))
            put(img, x, 5, wall_shade(x))
            put(img, x, 6, copper[0])
            put(img, x, 7, rim_shade(x))
            put(img, x, 8, wall_shade(x))
            put(img, x, 9, copper[0])
            put(img, x, 10, rim_shade(x))
            put(img, x, 11, wall_shade(x))
            put(img, x, 12, copper[2] if is_left else copper[1])
            put(img, x, 13, copper[0])

        elif dx == 2:
            # x = 7, 24 (outer side outline of Top basin #3, shoulder of Middle basin #2)
            vspan(img, x, 3, 5, copper[0])
            put(img, x, 6, copper[5] if is_left else copper[2])
            put(img, x, 7, copper[4] if is_left else copper[1])
            put(img, x, 8, copper[0])
            put(img, x, 9, copper[5] if is_left else copper[2])
            put(img, x, 10, copper[4] if is_left else copper[2])
            put(img, x, 11, copper[3] if is_left else copper[1])
            put(img, x, 12, copper[0])

        elif dx == 1:
            # x = 6, 25 (outer side outline of Middle basin #2, broad shoulder of Lowest basin #1)
            vspan(img, x, 5, 7, copper[0])
            put(img, x, 8, copper[5] if is_left else copper[3])
            put(img, x, 9, copper[4] if is_left else copper[2])
            put(img, x, 10, copper[3] if is_left else copper[1])
            put(img, x, 11, copper[2] if is_left else copper[1])
            put(img, x, 12, copper[0])

        elif dx == 0:
            # x = 5, 26 (outer side outline of Lowest basin #1)
            vspan(img, x, 7, 12, copper[0])

    # 3. Wide loop handles projecting from the sides of the lowest bowl (x=0..4 and x=27..31, y=7..13)
    # Left wide loop handle (open 2px loop hole at x=3..4, y=10)
    hspan(img, 1, 4, 7, copper[0])
    put(img, 0, 8, copper[0])
    put(img, 1, 8, copper[5])
    put(img, 2, 8, copper[5])
    put(img, 3, 8, copper[5])
    put(img, 4, 8, copper[4])
    put(img, 5, 8, brass[4])  # rivet lug on lowest basin side

    put(img, 0, 9, copper[0])
    put(img, 1, 9, copper[5])
    hspan(img, 2, 4, 9, copper[0])

    put(img, 0, 10, copper[0])
    put(img, 1, 10, copper[4])
    put(img, 2, 10, copper[0])
    # (3, 10) and (4, 10) remain transparent inside the wide loop

    put(img, 0, 11, copper[0])
    put(img, 1, 11, copper[3])
    hspan(img, 2, 4, 11, copper[0])

    put(img, 0, 12, copper[0])
    put(img, 1, 12, copper[3])
    put(img, 2, 12, copper[3])
    put(img, 3, 12, copper[3])
    put(img, 4, 12, copper[2])
    put(img, 5, 12, brass[3])  # lower rivet lug
    put(img, 5, 13, copper[0])
    hspan(img, 1, 4, 13, copper[0])

    # Right wide loop handle (open 2px loop hole at x=27..28, y=10)
    hspan(img, 27, 30, 7, copper[0])
    put(img, 26, 8, brass[3])  # rivet lug on right side
    put(img, 27, 8, copper[4])
    put(img, 28, 8, copper[4])
    put(img, 29, 8, copper[3])
    put(img, 30, 8, copper[3])
    put(img, 31, 8, copper[0])

    hspan(img, 27, 29, 9, copper[0])
    put(img, 30, 9, copper[3])
    put(img, 31, 9, copper[0])

    # (27, 10) and (28, 10) remain transparent inside the wide loop
    put(img, 29, 10, copper[0])
    put(img, 30, 10, copper[2])
    put(img, 31, 10, copper[0])

    hspan(img, 27, 29, 11, copper[0])
    put(img, 30, 11, copper[2])
    put(img, 31, 11, copper[0])

    put(img, 26, 12, brass[2])  # lower rivet lug
    put(img, 26, 13, copper[0])
    put(img, 27, 12, copper[2])
    put(img, 28, 12, copper[2])
    put(img, 29, 12, copper[2])
    put(img, 30, 12, copper[1])
    put(img, 31, 12, copper[0])
    hspan(img, 27, 30, 13, copper[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-ribbon-spools", (32, 32), draw_ribbon_spools()),
        ("fa-market-copper-nesting-pans", (32, 16), draw_copper_nesting_pans()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()