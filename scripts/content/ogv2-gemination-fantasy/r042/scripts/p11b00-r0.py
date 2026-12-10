import os
import sys
from PIL import Image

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vspan(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{name}: non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{name}: color {(r, g, b)} not in locked palette at pixel index {idx}")


def draw_tripod_stowed():
    """
    32x16 px in strict 3/4 top-down view:
    Three wooden poles bundled together with rope and leaning against a stone rock,
    with a short steel chain and pot hook hanging freely beneath the rope binding.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    stone = PAL["stone"]
    conc = PAL["concrete"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    fwood = PAL["floorwood"]
    straw = PAL["straw"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    shd = PAL["asphalt"]

    # 1. Soft opaque ground contact shadows under rock, pole butts, and hanging hook
    px(img, 2, 8, shd[1])
    hspan(img, 1, 2, 11, shd[0])
    hspan(img, 3, 7, 14, shd[0])
    hspan(img, 4, 6, 15, shd[1])
    hspan(img, 12, 15, 15, shd[1])
    hspan(img, 18, 30, 14, shd[0])
    hspan(img, 20, 29, 15, shd[1])

    # 2. Stout 3/4 stone rock on the right (x=18..30, y=4..14)
    # Top outline
    hspan(img, 22, 26, 4, stone[0])
    # Top plane (y=5..8, ~40% of rock height, lit from top-left)
    hspan(img, 20, 21, 5, stone[0])
    hspan(img, 22, 25, 5, conc[6])
    px(img, 26, 5, conc[5])
    hspan(img, 27, 28, 5, stone[0])

    px(img, 19, 6, stone[0])
    hspan(img, 20, 24, 6, conc[5])
    hspan(img, 25, 27, 6, conc[4])
    px(img, 28, 6, conc[3])
    px(img, 29, 6, stone[0])

    px(img, 18, 7, stone[0])
    hspan(img, 19, 23, 7, conc[5])
    hspan(img, 24, 26, 7, conc[4])
    hspan(img, 27, 28, 7, conc[3])
    px(img, 29, 7, conc[2])
    px(img, 30, 7, stone[0])

    px(img, 18, 8, stone[0])
    hspan(img, 19, 22, 8, conc[4])
    hspan(img, 23, 25, 8, conc[5])
    hspan(img, 26, 27, 8, conc[3])
    hspan(img, 28, 29, 8, conc[2])
    px(img, 30, 8, stone[0])

    # Front faceted face of rock (y=9..13) + bottom outline
    px(img, 18, 9, stone[0])
    hspan(img, 19, 23, 9, conc[2])  # slight contact shadow from Pole 3 resting above
    px(img, 24, 9, conc[1])         # diagonal rock fissure
    hspan(img, 25, 27, 9, conc[3])
    hspan(img, 28, 29, 9, conc[2])
    px(img, 30, 9, stone[0])

    px(img, 18, 10, stone[0])
    hspan(img, 19, 22, 10, conc[3])
    px(img, 23, 10, conc[2])
    px(img, 24, 10, conc[1])
    px(img, 25, 10, conc[1])
    hspan(img, 26, 27, 10, conc[2])
    hspan(img, 28, 29, 10, conc[1])
    px(img, 30, 10, stone[0])

    px(img, 18, 11, stone[0])
    hspan(img, 19, 23, 11, conc[2])
    hspan(img, 24, 25, 11, conc[2])
    px(img, 26, 11, conc[1])
    hspan(img, 27, 29, 11, conc[1])
    px(img, 30, 11, stone[0])

    px(img, 18, 12, stone[0])
    hspan(img, 19, 22, 12, conc[2])
    hspan(img, 23, 27, 12, conc[1])
    hspan(img, 28, 29, 12, stone[1])
    px(img, 30, 12, stone[0])

    px(img, 19, 13, stone[0])
    hspan(img, 20, 23, 13, conc[1])
    hspan(img, 24, 28, 13, stone[1])
    px(img, 29, 13, stone[0])

    hspan(img, 20, 28, 14, stone[0])

    # 3. Three splayed wooden poles bundled at x=13..15 and leaning onto the rock
    # Helper to draw a 2px-thick pole segment with wood[0] outlines
    pole1_y = {
        2: 6, 3: 6,
        4: 5, 5: 5, 6: 5, 7: 5,
        8: 4, 9: 4, 10: 4, 11: 4,
        12: 3, 13: 3, 14: 3, 15: 3,
        16: 2, 17: 2, 18: 2, 19: 2,
        20: 1, 21: 1, 22: 1, 23: 1, 24: 1,
    }
    pole2_y = {
        1: 9, 2: 9, 3: 9,
        4: 8, 5: 8, 6: 8, 7: 8,
        8: 7, 9: 7, 10: 7, 11: 7,
        12: 6,
        13: 5, 14: 5, 15: 5, 16: 5,
        17: 4, 18: 4, 19: 4, 20: 4,
        21: 4, 22: 4, 23: 4, 24: 4, 25: 4, 26: 4,
    }
    pole3_y = {
        3: 12, 4: 12, 5: 12,
        6: 11, 7: 11, 8: 11,
        9: 10, 10: 10,
        11: 9,
        12: 8,
        13: 7, 14: 7, 15: 7, 16: 7,
        17: 7, 18: 7, 19: 7,
        20: 7, 21: 7, 22: 7, 23: 7,
    }

    # Paint dark wood[0] outlines around all three poles first
    for pmap in (pole1_y, pole2_y, pole3_y):
        xs = sorted(pmap.keys())
        min_x, max_x = xs[0], xs[-1]
        for x, y in pmap.items():
            px(img, x, y - 1, wood[0])
            px(img, x, y + 2, wood[0])
        vspan(img, min_x - 1, pmap[min_x], pmap[min_x] + 1, wood[0])
        vspan(img, max_x + 1, pmap[max_x], pmap[max_x] + 1, wood[0])

    # Paint Pole 1 core (upper/back pole - warm cedar)
    for x, y in pole1_y.items():
        if x == 2:
            px(img, x, y, cedar[6])
            px(img, x, y + 1, cedar[5])
        elif x == 24:
            px(img, x, y, cedar[5])
            px(img, x, y + 1, cedar[3])
        else:
            px(img, x, y, cedar[5] if x < 20 else cedar[6])
            px(img, x, y + 1, cedar[3])

    # Paint Pole 2 core (middle pole - rich contrasting floorwood)
    for x, y in pole2_y.items():
        if x == 1:
            px(img, x, y, cream[5])
            px(img, x, y + 1, fwood[5])
        elif x == 26:
            px(img, x, y, fwood[5])
            px(img, x, y + 1, fwood[3])
        else:
            px(img, x, y, fwood[5])
            px(img, x, y + 1, fwood[3] if x < 22 else fwood[4])

    # Paint Pole 3 core (lower/front pole - cedar + wood)
    for x, y in pole3_y.items():
        if x == 3:
            px(img, x, y, cedar[6])
            px(img, x, y + 1, cedar[4])
        elif x == 23:
            px(img, x, y, cedar[4])
            px(img, x, y + 1, wood[4])
        else:
            px(img, x, y, cedar[4] if x > 14 else cedar[5])
            px(img, x, y + 1, wood[4])

    # 4. Short steel chain and curved J-hook hanging below the rope tie (x=11..16, y=9..15)
    # Chain links under rope
    px(img, 14, 9, steel[0])
    px(img, 15, 9, steel[5])
    px(img, 16, 9, steel[0])

    px(img, 14, 10, steel[4])
    px(img, 15, 10, steel[2])
    px(img, 16, 10, steel[0])

    # Hook vertical shank
    px(img, 14, 11, steel[0])
    px(img, 15, 11, steel[5])
    px(img, 16, 11, steel[0])

    px(img, 12, 11, steel[0])
    px(img, 12, 12, steel[6])  # gleaming upturned hook point
    px(img, 11, 12, steel[0])
    px(img, 14, 12, steel[0])
    px(img, 15, 12, steel[4])
    px(img, 16, 12, steel[0])

    px(img, 11, 13, steel[0])
    px(img, 12, 13, steel[5])
    px(img, 13, 13, steel[0])
    px(img, 14, 13, steel[0])
    px(img, 15, 13, steel[3])
    px(img, 16, 13, steel[0])

    # Hook bottom bend
    px(img, 12, 14, steel[0])
    px(img, 13, 14, steel[4])
    px(img, 14, 14, steel[3])
    px(img, 15, 14, steel[0])

    px(img, 13, 15, steel[0])
    px(img, 14, 15, steel[0])

    # 5. Rope binding wrapped tightly around the 3 poles at x=13..15, y=2..9
    hspan(img, 13, 15, 2, straw[0])
    hspan(img, 13, 15, 9, straw[0])
    vspan(img, 12, 3, 8, straw[0])
    vspan(img, 16, 3, 8, straw[0])

    # Three distinct rope coils + cross-knot
    for rx, hi, mid, lo in (
        (13, straw[5], straw[4], straw[2]),
        (14, straw[4], straw[3], straw[1]),
        (15, straw[5], straw[3], straw[2]),
    ):
        px(img, rx, 3, hi)
        px(img, rx, 4, hi)
        px(img, rx, 5, mid)
        px(img, rx, 6, mid)
        px(img, rx, 7, lo)
        px(img, rx, 8, straw[1])

    # Horizontal cinch knot detail across the middle of the lashing
    px(img, 13, 5, straw[5])
    px(img, 14, 5, straw[5])
    px(img, 15, 6, straw[4])
    px(img, 16, 5, straw[3])
    px(img, 16, 6, straw[2])
    px(img, 17, 5, straw[0])
    px(img, 17, 6, straw[0])

    return img


def draw_split_pack():
    """
    32x32 px in strict 3/4 top-down view:
    A rigid brown leather travel case opened flat on the ground like a book,
    two halves side by side, neatly folded shirts in the left half and small
    metal camp tins in the right half, seen from above at an angle.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cha = PAL["cha"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    white = PAL["white"]
    steel = PAL["steel"]
    red = PAL["red"]
    kawara = PAL["kawara"]
    shd = PAL["asphalt"]

    # 1. Opaque ground contact shadow underneath the two flat-lying halves
    hspan(img, 2, 14, 28, shd[0])
    hspan(img, 17, 29, 28, shd[0])
    hspan(img, 15, 16, 27, shd[0])
    hspan(img, 15, 16, 28, shd[1])
    hspan(img, 3, 14, 29, shd[1])
    hspan(img, 17, 28, 29, shd[1])

    # 2. Outer leather case shell (opened flat like a book: left half x=1..15, right half x=16..30)
    # Back top edge with center book-spine notch at x=15..16 and 3/4 perspective corner taper at y=3..4
    hspan(img, 3, 14, 3, cha[0])
    hspan(img, 17, 28, 3, cha[0])
    hspan(img, 15, 16, 4, cha[0])

    # Row y=4: lit top-back leather rim
    px(img, 2, 4, cha[0])
    hspan(img, 3, 9, 4, cha[6])
    hspan(img, 10, 14, 4, cha[5])
    hspan(img, 17, 22, 4, cha[5])
    hspan(img, 23, 28, 4, cha[4])
    px(img, 29, 4, cha[0])

    # Side walls and center spine for top foreshortened tray area (y=5..18)
    for y in range(5, 19):
        # Left outer rim
        px(img, 1, y, cha[0])
        px(img, 2, y, cha[6] if y < 11 else cha[5])
        # Center split spine (two inner case walls meeting side-by-side)
        px(img, 14, y, cha[4])
        px(img, 15, y, cha[0])
        px(img, 16, y, cha[0])
        px(img, 17, y, cha[4] if y < 12 else cha[3])
        # Right outer rim (shaded darker per top-left light)
        px(img, 29, y, cha[4] if y < 10 else cha[3])
        px(img, 30, y, cha[0])

    # Dark recessed interior tray lining (y=5..17)
    fill_rect(img, 3, 5, 13, 17, dwood[0])
    fill_rect(img, 18, 5, 28, 17, dwood[0])
    # Visible 1px inner back leather wall drop at y=5
    hspan(img, 3, 13, 5, cha[2])
    hspan(img, 18, 28, 5, cha[2])

    # Front top leather rim lip at y=18
    hspan(img, 2, 9, 18, cha[6])
    hspan(img, 10, 14, 18, cha[5])
    px(img, 15, 18, cha[1])
    px(img, 16, 18, cha[1])
    hspan(img, 17, 23, 18, cha[5])
    hspan(img, 24, 29, 18, cha[4])

    # 3. Left Half Contents (x=3..13, y=6..17): Two neatly stacked horizontal folded shirts
    # --- Back Folded Shirt: Blue Chambray Shirt (x=3..13, y=6..11) ---
    hspan(img, 4, 12, 6, blue[0])
    px(img, 3, 7, blue[0])
    hspan(img, 4, 8, 7, blue[5])
    hspan(img, 9, 12, 7, blue[4])
    px(img, 13, 7, blue[0])

    px(img, 3, 8, blue[0])
    hspan(img, 4, 6, 8, blue[5])
    px(img, 7, 8, blue[3])       # neat vertical placket fold line
    px(img, 8, 8, white[5])      # small shirt button
    hspan(img, 9, 11, 8, blue[4])
    px(img, 12, 8, blue[3])
    px(img, 13, 8, blue[0])

    px(img, 3, 9, blue[0])
    hspan(img, 4, 7, 9, blue[4])
    hspan(img, 8, 12, 9, blue[3])  # horizontal folded sleeve seam
    px(img, 13, 9, blue[0])

    # 3D rounded front folded edge of blue shirt showing fabric layer thickness
    px(img, 3, 10, blue[0])
    px(img, 4, 10, blue[2])
    hspan(img, 5, 9, 10, blue[3])
    hspan(img, 10, 11, 10, blue[2])
    px(img, 12, 10, blue[1])
    px(img, 13, 10, blue[0])

    hspan(img, 4, 12, 11, blue[0])

    # --- Front Folded Shirt: Warm Cream Camp Shirt (x=3..13, y=12..17) ---
    px(img, 3, 12, cream[0])
    hspan(img, 4, 8, 12, cream[6])
    hspan(img, 9, 12, 12, cream[5])
    px(img, 13, 12, cream[0])

    px(img, 3, 13, cream[0])
    hspan(img, 4, 7, 13, cream[5])
    px(img, 8, 13, cream[3])     # placket crease
    px(img, 9, 13, wood[4])      # wooden button
    hspan(img, 10, 12, 13, cream[4])
    px(img, 13, 13, cream[0])

    px(img, 3, 14, cream[0])
    hspan(img, 4, 8, 14, cream[4])  # horizontal sleeve fold line
    hspan(img, 9, 12, 14, cream[3])
    px(img, 13, 14, cream[0])

    px(img, 3, 15, cream[0])
    hspan(img, 4, 9, 15, cream[5])  # lower folded layer top
    hspan(img, 10, 12, 15, cream[4])
    px(img, 13, 15, cream[0])

    # 3D front folded hem of cream shirt
    px(img, 3, 16, cream[0])
    hspan(img, 4, 8, 16, cream[3])
    hspan(img, 9, 11, 16, cream[2])
    px(img, 12, 16, cream[1])
    px(img, 13, 16, cream[0])

    hspan(img, 4, 12, 17, cream[0])

    # 4. Right Half Contents (x=18..28, y=6..17): Four small camp tins in fitted compartments
    # Thin wooden compartment divider down x=23
    vspan(img, 23, 6, 16, wood[4])
    px(img, 23, 17, wood[2])

    # --- Tin 1 (Top-Left, x=18..22, y=6..11): Round cylindrical silver steel tin ---
    hspan(img, 19, 21, 6, steel[0])
    px(img, 18, 7, steel[0])
    px(img, 19, 7, steel[6])
    hspan(img, 20, 21, 7, steel[5])
    px(img, 22, 7, steel[0])

    px(img, 18, 8, steel[0])
    hspan(img, 19, 20, 8, steel[5])
    px(img, 21, 8, steel[4])
    px(img, 22, 8, steel[0])

    px(img, 18, 9, steel[0])
    px(img, 19, 9, steel[4])
    px(img, 20, 9, steel[3])
    px(img, 21, 9, steel[2])
    px(img, 22, 9, steel[0])

    px(img, 18, 10, steel[0])
    px(img, 19, 10, steel[3])
    px(img, 20, 10, steel[2])
    px(img, 21, 10, steel[1])
    px(img, 22, 10, steel[0])
    hspan(img, 19, 21, 11, steel[0])

    # --- Tin 2 (Top-Right, x=24..28, y=6..11): Round cylindrical brass salve/tea tin ---
    hspan(img, 25, 27, 6, yellow[0])
    px(img, 24, 7, yellow[0])
    px(img, 25, 7, yellow[5])
    hspan(img, 26, 27, 7, yellow[4])
    px(img, 28, 7, yellow[0])

    px(img, 24, 8, yellow[0])
    hspan(img, 25, 26, 8, yellow[4])
    px(img, 27, 8, yellow[3])
    px(img, 28, 8, yellow[0])

    px(img, 24, 9, yellow[0])
    px(img, 25, 9, yellow[3])
    px(img, 26, 9, yellow[2])
    px(img, 27, 9, yellow[1])
    px(img, 28, 9, yellow[0])

    px(img, 24, 10, yellow[0])
    px(img, 25, 10, yellow[2])
    hspan(img, 26, 27, 10, yellow[1])
    px(img, 28, 10, yellow[0])
    hspan(img, 25, 27, 11, yellow[0])

    # --- Tin 3 (Bottom-Left, x=18..22, y=12..17): Rectangular red-labeled ration tin with steel lid ---
    hspan(img, 18, 22, 12, steel[0])
    px(img, 18, 13, steel[0])
    px(img, 19, 13, steel[6])
    hspan(img, 20, 21, 13, steel[5])
    px(img, 22, 13, steel[0])

    px(img, 18, 14, steel[0])
    hspan(img, 19, 20, 14, steel[5])
    px(img, 21, 14, steel[4])
    px(img, 22, 14, steel[0])

    px(img, 18, 15, red[0])
    px(img, 19, 15, red[4])
    px(img, 20, 15, red[3])
    px(img, 21, 15, red[2])
    px(img, 22, 15, red[0])

    px(img, 18, 16, red[0])
    px(img, 19, 16, red[3])
    px(img, 20, 16, red[2])
    px(img, 21, 16, red[1])
    px(img, 22, 16, red[0])
    hspan(img, 18, 22, 17, red[0])

    # --- Tin 4 (Bottom-Right, x=24..28, y=12..17): Rectangular stamped blue-steel biscuit tin ---
    hspan(img, 24, 28, 12, kawara[0])
    px(img, 24, 13, kawara[0])
    px(img, 25, 13, kawara[7])
    hspan(img, 26, 27, 13, kawara[6])
    px(img, 28, 13, kawara[0])

    px(img, 24, 14, kawara[0])
    px(img, 25, 14, kawara[6])
    px(img, 26, 14, kawara[4])  # stamped lid recess
    px(img, 27, 14, kawara[5])
    px(img, 28, 14, kawara[0])

    px(img, 24, 15, kawara[0])
    px(img, 25, 15, kawara[4])
    px(img, 26, 15, kawara[3])
    px(img, 27, 15, kawara[2])
    px(img, 28, 15, kawara[0])

    px(img, 24, 16, kawara[0])
    px(img, 25, 16, kawara[3])
    hspan(img, 26, 27, 16, kawara[2])
    px(img, 28, 16, kawara[0])
    hspan(img, 24, 28, 17, kawara[0])

    # Brass hinge clasps bridging the center spine (x=15..16)
    for hy in (7, 15):
        px(img, 15, hy, yellow[4])
        px(img, 16, hy, yellow[3])
        px(img, 15, hy + 1, yellow[2])
        px(img, 16, hy + 1, yellow[1])

    # 5. Front Vertical 3D Leather Wall of both halves (y=19..27)
    for y in range(19, 27):
        px(img, 1, y, cha[0])
        px(img, 15, y, cha[0])
        px(img, 16, y, cha[0])
        px(img, 30, y, cha[0])

        if y == 19:
            # Upper bevel highlight below top lip
            hspan(img, 2, 14, y, cha[2])
            hspan(img, 17, 29, y, cha[1])
        elif y in (20, 21):
            hspan(img, 2, 11, y, cha[4])
            hspan(img, 12, 14, y, cha[3])
            hspan(img, 17, 24, y, cha[3])
            hspan(img, 25, 29, y, cha[2])
        elif y in (22, 23, 24):
            hspan(img, 2, 10, y, cha[3])
            hspan(img, 11, 14, y, cha[2])
            hspan(img, 17, 23, y, cha[2])
            hspan(img, 24, 29, y, cha[1])
        else:
            # Lower shaded base bevel (y=25, 26)
            hspan(img, 2, 9, y, cha[2])
            hspan(img, 10, 14, y, cha[1])
            hspan(img, 17, 29, y, cha[1])

    # Recessed front leather panel stitching lines
    hspan(img, 4, 13, 25, cha[1])
    hspan(img, 18, 27, 25, dwood[1])

    # Bottom leather outline (y=27) with split notch at center spine (x=15..16)
    hspan(img, 2, 14, 27, cha[0])
    hspan(img, 17, 29, 27, cha[0])

    # Brass corner guards on front exterior corners
    # Left front corners (x=2..3)
    px(img, 2, 18, yellow[5])
    px(img, 3, 18, yellow[4])
    px(img, 2, 19, yellow[4])
    px(img, 3, 19, yellow[3])

    px(img, 2, 25, yellow[4])
    px(img, 3, 25, yellow[3])
    px(img, 2, 26, yellow[3])
    px(img, 3, 26, yellow[2])
    hspan(img, 2, 3, 27, yellow[0])

    # Right front corners (x=28..29)
    px(img, 28, 18, yellow[4])
    px(img, 29, 18, yellow[3])
    px(img, 28, 19, yellow[3])
    px(img, 29, 19, yellow[2])

    px(img, 28, 25, yellow[3])
    px(img, 29, 25, yellow[2])
    px(img, 28, 26, yellow[2])
    px(img, 29, 26, yellow[1])
    hspan(img, 28, 29, 27, yellow[0])

    # Vertical dark leather buckle straps and brass latches on each front half
    for sx in (7, 22):
        # Leather strap running over front lip and down front face
        hspan(img, sx, sx + 2, 18, wood[4])
        hspan(img, sx, sx + 2, 19, wood[2])
        fill_rect(img, sx, 20, sx + 2, 26, wood[1])
        vspan(img, sx, 20, 26, wood[2])
        hspan(img, sx, sx + 2, 27, wood[0])

        # Brass latch buckle plate (3x3 at y=21..23)
        px(img, sx, 21, yellow[5])
        px(img, sx + 1, 21, yellow[4])
        px(img, sx + 2, 21, yellow[3])

        px(img, sx, 22, yellow[4])
        px(img, sx + 1, 22, yellow[0])  # latch keyhole
        px(img, sx + 2, 22, yellow[2])

        px(img, sx, 23, yellow[3])
        px(img, sx + 1, 23, yellow[2])
        px(img, sx + 2, 23, yellow[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-tripod-stowed", (32, 16), draw_tripod_stowed()),
        ("fa-camp-split-pack", (32, 32), draw_split_pack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()