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
ALLOWED_RGBS = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{name}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def draw_temple_bell_bench():
    """
    48x32 px 3/4 top-down sprite:
    Red lacquered timber frame on a wide-footed low base bench, a row of four flat
    carved stone chime bars of descending lengths hanging on cords, and a small
    wooden mallet resting on the right half of the base.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    red = PAL["red"]
    yel = PAL["yellow"]
    straw = PAL["straw"]
    stone = PAL["ibushi"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    asph = PAL["asphalt"]

    # --- 1. Ground contact shadows under the two wide feet & bench apron ---
    hline(img, 2, 12, 30, asph[1])
    hline(img, 3, 11, 30, ink[0])
    put(img, 12, 29, asph[1])
    hline(img, 35, 45, 30, asph[1])
    hline(img, 36, 44, 30, ink[0])
    put(img, 35, 29, asph[1])
    # Subtle shadow tucked right under the raised center apron (y=28)
    hline(img, 12, 35, 28, ink[1])
    hline(img, 14, 33, 28, ink[0])

    # --- 2. Base bench & wide trestle feet (3/4 top-down: y=19..29) ---
    # Left & right wide trestle feet stick out slightly further back (y=19) and down (y=29)
    # Back shoulders of wide feet (y=19..20)
    for fx0, fx1 in ((2, 11), (36, 45)):
        hline(img, fx0 + 1, fx1 - 1, 19, red[0])
        hline(img, fx0, fx1, 20, red[0])
        hline(img, fx0 + 1, fx1 - 1, 20, red[4] if fx0 < 20 else red[3])

    # Main base bench top plane (x=2..45, y=20..25 -> 5px deep visible top surface)
    hline(img, 12, 35, 20, red[0])
    fill_rect(img, 3, 21, 44, 25, red[3])
    # Top-left lighting across the broad lacquered top surface
    hline(img, 3, 32, 21, red[4])
    hline(img, 4, 18, 21, red[5])
    hline(img, 3, 24, 22, red[4])
    fill_rect(img, 35, 23, 44, 25, red[2])
    hline(img, 3, 44, 25, red[2])
    # Side outlines of base top plane
    vline(img, 2, 20, 29, red[0])
    vline(img, 45, 20, 29, red[0])

    # Front rim border between top plane and vertical front face
    hline(img, 3, 11, 25, red[4])
    hline(img, 12, 35, 25, red[3])
    hline(img, 36, 44, 25, red[2])

    # Front vertical apron (center x=12..35, y=26..27)
    hline(img, 12, 25, 26, red[2])
    hline(img, 26, 35, 26, red[1])
    hline(img, 12, 35, 27, red[0])

    # Left wide trestle foot front face (x=2..11, y=26..29)
    fill_rect(img, 3, 26, 10, 28, red[2])
    hline(img, 3, 8, 26, red[3])
    vline(img, 10, 26, 28, red[1])
    vline(img, 11, 25, 29, red[0])
    hline(img, 2, 11, 29, red[0])
    # Gold bracket trim on left foot
    put(img, 4, 27, yel[3])
    put(img, 9, 27, yel[2])

    # Right wide trestle foot front face (x=36..45, y=26..29)
    fill_rect(img, 37, 26, 44, 28, red[1])
    hline(img, 37, 41, 26, red[2])
    vline(img, 36, 25, 29, red[0])
    hline(img, 36, 45, 29, red[0])
    # Gold bracket trim on right foot
    put(img, 38, 27, yel[2])
    put(img, 43, 27, yel[1])

    # --- 3. Vertical uprights & post collars (left x=5..9, right x=38..42) ---
    # Post mortise collars resting on the wide base top plane (y=21..24)
    fill_rect(img, 4, 21, 10, 24, red[0])
    fill_rect(img, 5, 22, 7, 23, red[4])
    fill_rect(img, 8, 22, 9, 23, red[2])
    hline(img, 10, 11, 23, red[1])  # cast shadow of left upright onto base

    fill_rect(img, 37, 21, 43, 24, red[0])
    fill_rect(img, 38, 22, 40, 23, red[3])
    fill_rect(img, 41, 22, 42, 23, red[1])
    hline(img, 43, 44, 23, red[1])  # cast shadow of right upright onto base

    # Left upright post (x=5..9, y=8..21) - 3D timber with front & right side plane
    for y in range(8, 22):
        put(img, 5, y, red[0])
        put(img, 6, y, red[4] if y < 15 else red[3])
        put(img, 7, y, red[3] if y < 17 else red[2])
        put(img, 8, y, red[1])
        put(img, 9, y, red[0])
    # Top beam cast shadow at top of left upright
    hline(img, 6, 8, 8, red[1])

    # Right upright post (x=38..42, y=8..21)
    for y in range(8, 22):
        put(img, 38, y, red[0])
        put(img, 39, y, red[3] if y < 14 else red[2])
        put(img, 40, y, red[2])
        put(img, 41, y, red[1])
        put(img, 42, y, red[0])
    hline(img, 39, 41, 8, red[1])

    # --- 4. Red lacquered top crossbeam (3/4 top-down: y=1..7, x=1..46) ---
    # Main beam outline (x=2..45, y=2..7) with upturned temple end-caps (x=1..4, x=43..46 at y=1)
    hline(img, 1, 4, 1, red[0])
    hline(img, 43, 46, 1, red[0])
    hline(img, 5, 42, 1, red[0])

    # Top plane of crossbeam (y=2..4: 3px deep 3/4 top surface)
    fill_rect(img, 2, 2, 45, 4, red[4])
    hline(img, 2, 34, 2, red[5])
    hline(img, 2, 18, 3, red[5])
    fill_rect(img, 36, 3, 45, 4, red[3])
    # Upturned end-cap bevel highlights
    put(img, 1, 2, red[0])
    put(img, 2, 2, red[5])
    put(img, 46, 2, red[0])
    put(img, 45, 2, red[3])
    vline(img, 1, 2, 5, red[0])
    vline(img, 46, 2, 5, red[0])
    put(img, 2, 6, red[0])
    put(img, 45, 6, red[0])

    # Front face of crossbeam (y=5..6) & bottom outline (y=7)
    hline(img, 3, 30, 5, red[3])
    hline(img, 31, 44, 5, red[2])
    hline(img, 3, 24, 6, red[2])
    hline(img, 25, 44, 6, red[1])
    hline(img, 3, 44, 7, red[0])

    # Decorative brass fittings on the beam over the two uprights
    for bx in (6, 39):
        fill_rect(img, bx, 5, bx + 2, 6, yel[2])
        put(img, bx, 5, yel[4])
        put(img, bx + 1, 5, yel[3])
        put(img, bx + 2, 6, yel[1])
        hline(img, bx, bx + 2, 3, yel[4] if bx < 20 else yel[3])

    # --- 5. Row of 4 flat stone chime bars of descending lengths on cords ---
    # Bars span x=11..15, 18..22, 25..29, 32..36 (5px wide each, 2px open air gaps)
    bars = [
        (11, 20),  # longest (11px tall: y=10..20)
        (18, 18),  # medium-long (9px tall: y=10..18)
        (25, 16),  # medium-short (7px tall: y=10..16)
        (32, 14),  # shortest (5px tall: y=10..14)
    ]
    for x0, y_end in bars:
        # Two vertical hanging cords per flat chime bar (y=8..9)
        put(img, x0 + 1, 8, straw[2])
        put(img, x0 + 1, 9, straw[4])
        put(img, x0 + 3, 8, straw[1])
        put(img, x0 + 3, 9, straw[3])

        # 3/4 top thickness bevel of the flat stone slab (y=10)
        put(img, x0, 10, stone[0])
        put(img, x0 + 1, 10, stone[7])
        put(img, x0 + 2, 10, stone[6])
        put(img, x0 + 3, 10, stone[5])
        put(img, x0 + 4, 10, stone[0])

        # Flat front stone face (y=11 .. y_end-1)
        for y in range(11, y_end):
            put(img, x0, y, stone[0])
            if y == y_end - 2 and (y_end - 10) >= 6:
                # Subtle horizontal strike-band engraving on stone bar
                put(img, x0 + 1, y, stone[4])
                put(img, x0 + 2, y, stone[3])
                put(img, x0 + 3, y, stone[2])
            elif y == 11:
                put(img, x0 + 1, y, stone[6])
                put(img, x0 + 2, y, stone[5])
                put(img, x0 + 3, y, stone[4])
            else:
                put(img, x0 + 1, y, stone[5])
                put(img, x0 + 2, y, stone[4])
                put(img, x0 + 3, y, stone[3] if y < y_end - 1 else stone[2])
            put(img, x0 + 4, y, stone[0])

        # Crisp flat squared bottom edge (y=y_end)
        hline(img, x0, x0 + 4, y_end, stone[0])

    # Tiny cast shadow from the longest left chime bar onto the back of the base
    hline(img, 12, 15, 21, red[1])

    # --- 6. Small wooden mallet resting on the right half of the base (x=20..34, y=21..25) ---
    # Subtle contact shadow of mallet on the red lacquered base top plane
    hline(img, 21, 29, 25, red[1])
    put(img, 34, 23, red[1])
    put(img, 34, 24, red[1])

    # Slender wooden handle (x=20..28, y=22..24)
    put(img, 20, 23, wood[0])
    hline(img, 21, 28, 22, wood[0])
    hline(img, 21, 25, 23, cedar[6])
    hline(img, 26, 28, 23, cedar[5])
    hline(img, 21, 28, 24, wood[0])

    # Cylindrical wooden striker head (x=29..33, y=21..25)
    hline(img, 30, 32, 21, wood[0])
    vline(img, 29, 22, 24, wood[0])
    vline(img, 33, 22, 24, wood[0])
    hline(img, 30, 32, 25, wood[0])
    # Lit 3/4 cylindrical barrel shading inside head (x=30..32, y=22..24)
    put(img, 30, 22, cedar[6])
    put(img, 31, 22, cedar[6])
    put(img, 32, 22, cedar[5])
    put(img, 30, 23, cedar[5])
    put(img, 31, 23, cedar[4])
    put(img, 32, 23, cedar[3])
    put(img, 30, 24, cedar[3])
    put(img, 31, 24, cedar[2])
    put(img, 32, 24, cedar[1])

    return img


def draw_moon_gazing_chair():
    """
    32x32 px 3/4 top-down sprite:
    Low warm-wood lounge chair whose high back curves gracefully like a crescent moon
    with upturned tips and open vertical backrest slats, a plush cream seat cushion
    seen from above, and four short wooden legs grounded on contact shadows.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fw = PAL["floorwood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    asph = PAL["asphalt"]

    # --- 1. Ground contact shadows under each of the 4 short legs ---
    # Back-left foot shadow (around x=3..5, y=24..25)
    hline(img, 2, 6, 25, asph[1])
    hline(img, 3, 5, 25, ink[0])
    put(img, 2, 24, asph[1])
    # Back-right foot shadow (around x=26..28, y=24..25)
    hline(img, 25, 29, 25, asph[1])
    hline(img, 26, 28, 25, ink[0])
    put(img, 29, 24, asph[1])
    # Front-left foot shadow (around x=6..9, y=29..30)
    hline(img, 5, 10, 30, asph[1])
    hline(img, 6, 9, 30, ink[0])
    put(img, 10, 29, asph[1])
    # Front-right foot shadow (around x=22..25, y=29..30)
    hline(img, 21, 26, 30, asph[1])
    hline(img, 22, 25, 30, ink[0])
    put(img, 26, 29, asph[1])

    # --- 2. Back two short wooden legs (visible at outer rear corners in 3/4 view) ---
    # Back-left leg (x=3..5, y=19..24)
    fill_rect(img, 3, 19, 5, 24, fw[0])
    vline(img, 4, 20, 23, fw[2])
    put(img, 4, 20, fw[3])
    # Back-right leg (x=26..28, y=19..24)
    fill_rect(img, 26, 19, 28, 24, fw[0])
    vline(img, 27, 20, 23, fw[1])
    put(img, 27, 20, fw[2])

    # --- 3. Open vertical backrest spindles & side stiles connecting crescent to seat ---
    # Leaving 2px open transparent gaps at x=7..8, x=12..13, x=18..19, x=23..24
    # Outer left curved arm/stile (x=4..6, y=7..15)
    for y in range(7, 16):
        put(img, 4, y, fw[0])
        put(img, 5, y, fw[4] if y < 12 else fw[3])
        put(img, 6, y, fw[0])
    # Left inner spindle (x=9..11, y=10..15)
    for y in range(10, 16):
        put(img, 9, y, fw[0])
        put(img, 10, y, fw[3] if y > 11 else fw[2])
        put(img, 11, y, fw[0])
    # Center splat (x=14..17, y=11..15)
    for y in range(11, 16):
        put(img, 14, y, fw[0])
        put(img, 15, y, fw[3] if y > 12 else fw[2])
        put(img, 16, y, fw[2] if y > 12 else fw[1])
        put(img, 17, y, fw[0])
    # Right inner spindle (x=20..22, y=10..15)
    for y in range(10, 16):
        put(img, 20, y, fw[0])
        put(img, 21, y, fw[2] if y > 11 else fw[1])
        put(img, 22, y, fw[0])
    # Outer right curved arm/stile (x=25..27, y=7..15)
    for y in range(7, 16):
        put(img, 25, y, fw[0])
        put(img, 26, y, fw[3] if y < 11 else fw[2])
        put(img, 27, y, fw[0])

    # --- 4. High curved crescent-moon wooden backrest (x=2..29, y=1..12) ---
    # Exact symmetric crescent profile: tapers to upturned horn tips at (3, 1) and (28, 1),
    # widest 6px belly at center (y=7..12)
    half_spans = {
        2: (2, 5),
        3: (1, 7),
        4: (2, 8),
        5: (3, 9),
        6: (4, 9),
        7: (4, 10),
        8: (5, 10),
        9: (5, 11),
        10: (6, 11),
        11: (6, 11),
        12: (6, 12),
        13: (7, 12),
        14: (7, 12),
        15: (7, 12),
    }
    crescent_spans = {}
    for x, span in half_spans.items():
        crescent_spans[x] = span
        crescent_spans[31 - x] = span

    crescent_pixels = set()
    for x, (yt, yb) in crescent_spans.items():
        for y in range(yt, yb + 1):
            crescent_pixels.add((x, y))

    for (x, y) in sorted(crescent_pixels):
        yt, yb = crescent_spans[x]
        # 4-connected boundary check for crisp 1px material outline
        is_border = (
            (x - 1, y) not in crescent_pixels
            or (x + 1, y) not in crescent_pixels
            or (x, y - 1) not in crescent_pixels
            or (x, y + 1) not in crescent_pixels
        )
        if is_border:
            put(img, x, y, fw[0])
        else:
            dy_from_top = y - yt
            # Upper rows of interior = visible 3/4 top bevel plane of the curved moon rail
            if dy_from_top <= 2:
                if x <= 11:
                    put(img, x, y, cedar[6] if dy_from_top == 1 else fw[5])
                elif x <= 20:
                    put(img, x, y, fw[5] if dy_from_top == 1 else fw[4])
                else:
                    put(img, x, y, fw[4] if dy_from_top == 1 else fw[3])
            else:
                # Lower rows = curved front wooden face of the crescent backrest
                if x <= 12:
                    put(img, x, y, fw[3])
                elif x <= 21:
                    put(img, x, y, fw[3] if y < yb - 1 else fw[2])
                else:
                    put(img, x, y, fw[2] if y < yb - 1 else fw[1])

    # Crisp specular highlight pixels right inside the upturned horn tips
    put(img, 3, 2, cedar[6])
    put(img, 3, 3, fw[5])
    put(img, 28, 2, fw[5])
    put(img, 28, 3, fw[4])

    # --- 5. Low lounge seat wooden side rails & front apron (y=15..25) ---
    # Rear/side wooden seat frame rails flanking the cushion
    for y in range(15, 20):
        # Left wooden side rail (x=3..6)
        put(img, 3, y, fw[0])
        put(img, 4, y, fw[5] if y < 18 else fw[4])
        put(img, 5, y, fw[4])
        put(img, 6, y, fw[3])
        # Right wooden side rail (x=25..28)
        put(img, 25, y, fw[3])
        put(img, 26, y, fw[4] if y < 18 else fw[3])
        put(img, 27, y, fw[3] if y < 18 else fw[2])
        put(img, 28, y, fw[0])
    hline(img, 3, 5, 19, fw[0])
    hline(img, 26, 28, 19, fw[0])

    # Forward wooden side seat borders (x=5..6 and x=25..26, y=20..22)
    for y in range(20, 23):
        put(img, 5, y, fw[0])
        put(img, 6, y, fw[4])
        put(img, 25, y, fw[3])
        put(img, 26, y, fw[0])

    # Wooden seat deck lip & front apron rail (x=5..26, y=23..25)
    put(img, 5, 23, fw[0])
    hline(img, 6, 17, 23, fw[4])
    hline(img, 18, 25, 23, fw[3])
    put(img, 26, 23, fw[0])

    put(img, 5, 24, fw[0])
    hline(img, 6, 14, 24, fw[3])
    hline(img, 15, 22, 24, fw[2])
    hline(img, 23, 25, 24, fw[1])
    put(img, 26, 24, fw[0])

    hline(img, 5, 26, 25, fw[0])

    # --- 6. Plush seat cushion seen from above (x=7..24, y=15..22) ---
    # Warm wood corners peeking around rounded cushion corners
    for cx, cy in ((7, 15), (24, 15), (7, 22), (24, 22)):
        put(img, cx, cy, fw[3] if cx < 16 else fw[2])

    # Cushion dark seam outline (cream[0])
    hline(img, 8, 23, 15, cream[0])
    hline(img, 8, 23, 22, cream[0])
    vline(img, 7, 16, 21, cream[0])
    vline(img, 24, 16, 21, cream[0])

    # Broad lit top plane of cushion (x=8..23, y=16..20)
    fill_rect(img, 8, 16, 23, 20, cream[5])
    hline(img, 8, 17, 16, cream[6])
    fill_rect(img, 8, 17, 14, 18, cream[6])
    fill_rect(img, 20, 17, 23, 20, cream[4])
    hline(img, 8, 18, 20, cream[4])
    hline(img, 19, 23, 20, cream[3])

    # Two subtle button-tuft dimples seen from above
    put(img, 12, 18, cream[2])
    put(img, 11, 18, cream[4])
    put(img, 13, 18, cream[6])

    put(img, 19, 18, cream[2])
    put(img, 18, 18, cream[3])
    put(img, 20, 18, cream[5])

    # Rounded front cushion bolster thickness (y=21)
    hline(img, 8, 14, 21, cream[3])
    hline(img, 15, 20, 21, cream[2])
    hline(img, 21, 23, 21, cream[1])

    # --- 7. Front two short wooden legs (x=6..9 and x=22..25, y=25..29) ---
    # Front-left leg
    for y in range(25, 29):
        put(img, 6, y, fw[0])
        put(img, 7, y, fw[4] if y > 25 else fw[2])
        put(img, 8, y, fw[2] if y > 25 else fw[1])
        put(img, 9, y, fw[0])
    hline(img, 6, 9, 29, fw[0])

    # Front-right leg
    for y in range(25, 29):
        put(img, 22, y, fw[0])
        put(img, 23, y, fw[3] if y > 25 else fw[1])
        put(img, 24, y, fw[1])
        put(img, 25, y, fw[0])
    hline(img, 22, 25, 29, fw[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-bell-bench", (48, 32), draw_temple_bell_bench()),
        ("fa-moon-gazing-chair", (32, 32), draw_moon_gazing_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()