import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def rect_fill(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_stone_slipper_pair():
    """32x16 px: Oversized ochre stone sandals on a dark rectangular slab,
    with high instep bands casting square shadows across the blunt toes."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = RAMPS["kuro"]
    asphalt = RAMPS["asphalt"]
    ochre = RAMPS["yellow"]

    # 1. Soft opaque contact shadow under and right of the dark rectangular slab
    rect_fill(draw, 3, 15, 28, 15, kuro[0])
    px(img, 2, 15, asphalt[1])
    px(img, 29, 15, asphalt[1])
    rect_fill(draw, 30, 7, 30, 13, kuro[0])
    px(img, 30, 6, asphalt[1])
    px(img, 30, 14, asphalt[1])

    # 2. Dark rectangular slab (x=1..29, y=4..14): top plane y=5..11, front face y=12..14
    rect_fill(draw, 1, 4, 29, 14, kuro[0])
    # Top plane fill
    rect_fill(draw, 2, 5, 28, 10, kuro[2])
    # Top-left illumination on dark stone slab
    rect_fill(draw, 2, 5, 16, 8, kuro[3])
    rect_fill(draw, 2, 9, 6, 10, kuro[3])
    rect_fill(draw, 17, 5, 23, 5, kuro[3])
    # Front-top horizontal bevel highlight of slab
    rect_fill(draw, 2, 11, 21, 11, kuro[4])
    rect_fill(draw, 22, 11, 28, 11, kuro[3])
    # Subtle stone chisel texture on slab top
    px(img, 3, 6, kuro[4])
    px(img, 15, 7, kuro[2])
    px(img, 27, 9, kuro[1])
    px(img, 26, 10, kuro[1])
    # Front vertical face of slab (y=12..13 above y=14 bottom outline)
    rect_fill(draw, 2, 12, 14, 12, kuro[2])
    rect_fill(draw, 15, 12, 28, 12, kuro[1])
    rect_fill(draw, 2, 13, 25, 13, kuro[1])
    rect_fill(draw, 26, 13, 28, 13, kuro[0])
    # Carved hairline seam on slab front face
    px(img, 16, 12, kuro[0])
    px(img, 16, 13, kuro[0])

    # 3. Cast shadows of the two sandals onto the dark slab (top-left light -> right/down)
    for sx in (4, 17):
        rect_fill(draw, sx + 11, 6, sx + 11, 11, kuro[1])
        rect_fill(draw, sx + 11, 7, sx + 11, 10, kuro[0])
        rect_fill(draw, sx + 3, 12, sx + 9, 12, kuro[0])

    # 4. Draw each oversized ochre stone sandal (width 11px: dx=0..10, y=1..12)
    for idx, sx in enumerate((4, 17)):
        # --- Heel footbed (y=1..4, dx=1..9) ---
        rect_fill(draw, sx + 2, 1, sx + 8, 1, ochre[0])
        px(img, sx + 1, 2, ochre[0])
        rect_fill(draw, sx + 2, 2, sx + 6, 2, ochre[3])
        px(img, sx + 3, 2, ochre[4])
        rect_fill(draw, sx + 7, 2, sx + 8, 2, ochre[2])
        px(img, sx + 9, 2, ochre[0])

        px(img, sx + 1, 3, ochre[0])
        rect_fill(draw, sx + 2, 3, sx + 5, 3, ochre[3])
        rect_fill(draw, sx + 6, 3, sx + 8, 3, ochre[2])
        px(img, sx + 9, 3, ochre[0])

        # --- Front blunt toe footbed & thick vertical toe front (y=7..12, dx=1..9) ---
        # Side outlines of blunt toe sole
        rect_fill(draw, sx + 1, 7, sx + 1, 11, ochre[0])
        rect_fill(draw, sx + 9, 7, sx + 9, 11, ochre[0])
        # Bottom blunt outline (straight flat blunt front edge)
        rect_fill(draw, sx + 2, 12, sx + 8, 12, ochre[0])

        # Sunlit top surface of blunt toe bed (y=7..10, dx=2..8)
        rect_fill(draw, sx + 2, 7, sx + 8, 10, ochre[3])
        # Bright sunlit left border and front blunt toe rim
        rect_fill(draw, sx + 2, 8, sx + 2, 10, ochre[4])
        rect_fill(draw, sx + 2, 10, sx + 6, 10, ochre[4])
        px(img, sx + 7, 10, ochre[3])
        # Slightly shaded right border of blunt toe bed (still lighter than cast shadow)
        rect_fill(draw, sx + 8, 8, sx + 8, 10, ochre[2])

        # CRISP SQUARE SHADOW cast by high instep band across the blunt toes (5x3 foreshortened square)
        rect_fill(draw, sx + 3, 7, sx + 7, 9, ochre[1])
        # Deepest occlusion line directly beneath the arch overhang
        rect_fill(draw, sx + 3, 7, sx + 6, 7, ochre[0])

        # Thick vertical front face of blunt stone sole (y=11, dx=2..8)
        rect_fill(draw, sx + 2, 11, sx + 5, 11, ochre[2])
        rect_fill(draw, sx + 6, 11, sx + 8, 11, ochre[1])

        # --- High arched instep band spanning dx=0..10 (rises 2px higher in center) ---
        # Left outer wall & anchor post (dx=0..1, y=3..8)
        rect_fill(draw, sx + 0, 4, sx + 0, 8, ochre[0])
        px(img, sx + 1, 3, ochre[0])
        rect_fill(draw, sx + 1, 4, sx + 1, 5, ochre[4])
        rect_fill(draw, sx + 1, 6, sx + 1, 7, ochre[3])
        px(img, sx + 1, 8, ochre[0])

        # Rising left shoulder of arch (dx=2, y=2..7)
        px(img, sx + 2, 2, ochre[0])
        rect_fill(draw, sx + 2, 3, sx + 2, 4, ochre[4])
        px(img, sx + 2, 5, ochre[3])
        px(img, sx + 2, 6, ochre[2])
        px(img, sx + 2, 7, ochre[0])

        # High central bridge crest of instep band (dx=3..7, y=2..6)
        # y=2: back-top outline; y=3..4: top plane of strap; y=5: vertical front face; y=6: underside arch lip
        rect_fill(draw, sx + 3, 2, sx + 7, 2, ochre[0])
        rect_fill(draw, sx + 3, 3, sx + 6, 3, ochre[4])
        px(img, sx + 3, 3, ochre[5])
        px(img, sx + 4, 3, ochre[5])
        px(img, sx + 7, 3, ochre[3])

        px(img, sx + 3, 4, ochre[4])
        rect_fill(draw, sx + 4, 4, sx + 6, 4, ochre[3])
        px(img, sx + 7, 4, ochre[2])

        px(img, sx + 3, 5, ochre[3])
        rect_fill(draw, sx + 4, 5, sx + 6, 5, ochre[2])
        px(img, sx + 7, 5, ochre[1])

        rect_fill(draw, sx + 3, 6, sx + 7, 6, ochre[0])

        # Descending right shoulder of arch (dx=8, y=2..7)
        px(img, sx + 8, 2, ochre[0])
        px(img, sx + 8, 3, ochre[3])
        px(img, sx + 8, 4, ochre[2])
        rect_fill(draw, sx + 8, 5, sx + 8, 6, ochre[1])
        px(img, sx + 8, 7, ochre[0])

        # Right anchor post & outer wall (dx=9..10, y=3..8)
        px(img, sx + 9, 3, ochre[0])
        px(img, sx + 9, 4, ochre[2])
        rect_fill(draw, sx + 9, 5, sx + 9, 7, ochre[1])
        px(img, sx + 9, 8, ochre[0])
        rect_fill(draw, sx + 10, 4, sx + 10, 8, ochre[0])

        # Subtle weathered stone detail per sandal
        if idx == 0:
            px(img, sx + 5, 4, ochre[2])
            px(img, sx + 4, 10, ochre[5])
        else:
            px(img, sx + 6, 3, ochre[3])
            px(img, sx + 3, 10, ochre[5])

    return img


def _apply_4neighbor_outline(img, mask_points, outline_color):
    for (x, y) in mask_points:
        if (
            (x - 1, y) not in mask_points
            or (x + 1, y) not in mask_points
            or (x, y - 1) not in mask_points
            or (x, y + 1) not in mask_points
        ):
            px(img, x, y, outline_color)


def draw_temple_bell_bench():
    """48x32 px: Three thick L-shaped jade chimes descend in size beneath a low red
    timber rail, with open gaps between their angled ends and wide feet under the uprights."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = RAMPS["red"]
    jade = RAMPS["green"]
    gold = RAMPS["yellow"]
    kuro = RAMPS["kuro"]
    asphalt = RAMPS["asphalt"]

    # 1. Soft opaque contact shadows strictly beneath the wide feet (keeps chime gaps 100% open)
    for fx in (1, 38):
        rect_fill(draw, fx + 1, 30, fx + 7, 30, kuro[0])
        px(img, fx, 30, asphalt[1])
        px(img, fx + 8, 30, kuro[1])

    # 2. Wide 3/4 timber trestle feet under the uprights:
    # Left foot x=1..9, y=22..29; Right foot x=38..46, y=22..29 (9px wide vs 4px upright)
    for fx in (1, 38):
        # Outer dark red timber outline
        rect_fill(draw, fx, 22, fx + 8, 29, red[0])
        # Chamfer back corners 1px for refined carpentry silhouette
        px(img, fx, 22, (0, 0, 0, 0))
        px(img, fx + 8, 22, (0, 0, 0, 0))
        px(img, fx + 1, 22, red[0])
        px(img, fx + 7, 22, red[0])
        px(img, fx, 23, red[0])
        px(img, fx + 8, 23, red[0])

        # Broad 3/4 top plane of wide foot (y=23..26)
        rect_fill(draw, fx + 1, 23, fx + 7, 25, red[3])
        rect_fill(draw, fx + 1, 23, fx + 3, 25, red[4])
        # Cast shadow from upright to bottom-right across the wide foot top plane
        rect_fill(draw, fx + 5, 24, fx + 7, 25, red[2])
        px(img, fx + 6, 25, red[1])

        # Front-top horizontal bevel highlight of wide foot (y=26)
        rect_fill(draw, fx + 1, 26, fx + 5, 26, red[4])
        px(img, fx + 1, 26, red[5])
        rect_fill(draw, fx + 6, 26, fx + 7, 26, red[3])

        # Front vertical face of wide foot (y=27..28 above y=29 outline)
        rect_fill(draw, fx + 1, 27, fx + 5, 27, red[2])
        rect_fill(draw, fx + 6, 27, fx + 7, 27, red[1])
        rect_fill(draw, fx + 1, 28, fx + 7, 28, red[1])
        px(img, fx + 7, 28, red[0])

    # 3. Uprights mortised into the center of each wide foot (Left x=3..6, Right x=41..44, y=10..25)
    for ux in (3, 41):
        rect_fill(draw, ux, 10, ux + 3, 25, red[0])
        # Sunlit left front face & shaded right side thickness
        rect_fill(draw, ux + 1, 11, ux + 1, 24, red[3])
        rect_fill(draw, ux + 1, 14, ux + 1, 22, red[4])
        rect_fill(draw, ux + 2, 11, ux + 2, 24, red[2])
        # Under-rail overhang cast shadow at top of upright (y=11..12)
        px(img, ux + 1, 11, red[1])
        px(img, ux + 2, 11, red[1])
        px(img, ux + 2, 12, red[1])

    # 4. Low red timber horizontal rail (x=1..46, y=3..10)
    # Top plane y=3..7 (5px deep), front face y=8..10 (3px tall)
    rect_fill(draw, 1, 3, 46, 10, red[0])
    # Top-back corner subtle 1px bevel
    px(img, 1, 3, (0, 0, 0, 0))
    px(img, 46, 3, (0, 0, 0, 0))
    px(img, 2, 3, red[0])
    px(img, 45, 3, red[0])
    px(img, 1, 4, red[0])
    px(img, 46, 4, red[0])

    # Broad 3/4 top surface of red timber rail (y=4..6, x=2..44)
    rect_fill(draw, 2, 4, 44, 6, red[3])
    # Sunlit wood grain streaks on top plane
    rect_fill(draw, 2, 4, 24, 4, red[4])
    rect_fill(draw, 8, 5, 19, 5, red[4])
    rect_fill(draw, 27, 5, 35, 5, red[4])
    rect_fill(draw, 36, 6, 44, 6, red[2])

    # Flush mortise-tenon caps of the two uprights visible on top of the timber rail
    for tx in (3, 41):
        rect_fill(draw, tx, 4, tx + 3, 6, red[2])
        rect_fill(draw, tx + 1, 4, tx + 2, 5, red[4])
        px(img, tx + 3, 5, red[1])
        px(img, tx + 3, 6, red[1])

    # Crisp front-top bevel highlight of rail (y=7)
    rect_fill(draw, 2, 7, 34, 7, red[4])
    rect_fill(draw, 3, 7, 14, 7, red[5])
    rect_fill(draw, 35, 7, 44, 7, red[3])

    # Front vertical face of rail (y=8..9) + right 3/4 end-grain face (x=45, y=5..9)
    rect_fill(draw, 2, 8, 35, 8, red[2])
    rect_fill(draw, 36, 8, 44, 8, red[1])
    rect_fill(draw, 2, 9, 44, 9, red[1])
    # Joinery peg highlights on front beam face over uprights
    for px_x in (4, 5, 42, 43):
        px(img, px_x, 8, red[3])
    rect_fill(draw, 45, 5, 45, 9, red[1])
    px(img, 45, 9, red[0])

    # 5. Golden suspension cords at y=11 connecting rail (y=10) to the 3 jade chimes (y=12)
    for cx in (12, 23, 33):
        px(img, cx, 11, gold[0])
        px(img, cx + 1, 11, gold[4])
        px(img, cx + 2, 11, gold[0])

    # 6. Three thick L-shaped jade chimes descending in size with open transparent gaps:
    # Gap left: x=7..10 | Chime 1: x=11..19, y=12..27
    # Open Gap 1: x=20..21 (2px full alpha=0) | Chime 2: x=22..29, y=12..24
    # Open Gap 2: x=30..31 (2px full alpha=0) | Chime 3: x=32..38, y=12..20
    # Open Gap right: x=39..40 & y=21 open above right foot!

    # --- Chime 1 (Large: 9x16 px, x=11..19, y=12..27) ---
    c1_mask = set()
    for x in range(11, 16):
        for y in range(12, 26):
            c1_mask.add((x, y))
    c1_mask.discard((11, 25))  # Angled outer elbow bevel
    for x in (15, 16):
        for y in range(20, 26):
            c1_mask.add((x, y))
    for x in (17, 18):
        for y in range(21, 27):
            c1_mask.add((x, y))
    for y in range(22, 27):
        c1_mask.add((19, y))

    for (x, y) in c1_mask:
        px(img, x, y, jade[2])
    _apply_4neighbor_outline(img, c1_mask, jade[0])
    # 3/4 top bevel plane on upper stem & interior jade volume
    px(img, 12, 13, jade[5])
    px(img, 13, 13, jade[5])
    px(img, 14, 13, jade[4])
    px(img, 12, 14, jade[4])
    px(img, 13, 14, jade[4])
    px(img, 14, 14, jade[3])
    rect_fill(draw, 12, 15, 12, 23, jade[4])
    rect_fill(draw, 13, 15, 13, 23, jade[3])
    # Shaded 3/4 right thickness wall of vertical limb
    rect_fill(draw, 14, 15, 14, 20, jade[1])
    # Luminous diagonal jade vein
    px(img, 12, 18, jade[5])
    px(img, 13, 19, jade[4])
    # 3/4 top bevel plane & front shading on angled lower L-arm
    px(img, 15, 21, jade[4])
    px(img, 16, 21, jade[5])
    px(img, 17, 22, jade[4])
    px(img, 18, 22, jade[4])
    rect_fill(draw, 14, 21, 16, 23, jade[3])
    px(img, 15, 21, jade[4])
    px(img, 16, 21, jade[5])
    rect_fill(draw, 17, 23, 17, 24, jade[3])
    rect_fill(draw, 12, 24, 16, 24, jade[1])
    px(img, 12, 24, jade[2])
    rect_fill(draw, 17, 25, 18, 25, jade[1])
    rect_fill(draw, 18, 23, 18, 25, jade[1])

    # --- Chime 2 (Medium: 8x13 px, x=22..29, y=12..24) ---
    c2_mask = set()
    for x in range(22, 27):
        for y in range(12, 23):
            c2_mask.add((x, y))
    c2_mask.discard((22, 22))
    for x in (26, 27):
        for y in range(18, 23):
            c2_mask.add((x, y))
    for y in range(19, 24):
        c2_mask.add((28, y))
    for y in range(20, 24):
        c2_mask.add((29, y))

    for (x, y) in c2_mask:
        px(img, x, y, jade[2])
    _apply_4neighbor_outline(img, c2_mask, jade[0])
    # 3/4 top bevel & volume on upper stem
    px(img, 23, 13, jade[5])
    px(img, 24, 13, jade[5])
    px(img, 25, 13, jade[4])
    px(img, 23, 14, jade[4])
    px(img, 24, 14, jade[3])
    rect_fill(draw, 23, 15, 23, 20, jade[4])
    rect_fill(draw, 24, 15, 24, 20, jade[3])
    rect_fill(draw, 25, 14, 25, 18, jade[1])
    px(img, 23, 17, jade[5])
    # 3/4 top bevel & shading on angled lower L-arm
    px(img, 26, 19, jade[4])
    px(img, 27, 19, jade[5])
    px(img, 28, 20, jade[4])
    rect_fill(draw, 25, 19, 27, 20, jade[3])
    px(img, 26, 19, jade[4])
    px(img, 27, 19, jade[5])
    rect_fill(draw, 23, 21, 27, 21, jade[1])
    px(img, 23, 21, jade[2])
    rect_fill(draw, 28, 21, 28, 22, jade[1])

    # --- Chime 3 (Small: 7x9 px, x=32..38, y=12..20) ---
    c3_mask = set()
    for x in range(32, 36):
        for y in range(12, 20):
            c3_mask.add((x, y))
    c3_mask.discard((32, 19))
    for x in (35, 36):
        for y in range(15, 20):
            c3_mask.add((x, y))
    for y in range(16, 21):
        c3_mask.add((37, y))
    for y in range(17, 21):
        c3_mask.add((38, y))

    for (x, y) in c3_mask:
        px(img, x, y, jade[2])
    _apply_4neighbor_outline(img, c3_mask, jade[0])
    # 3/4 top bevel & volume on upper stem
    px(img, 33, 13, jade[5])
    px(img, 34, 13, jade[4])
    rect_fill(draw, 33, 14, 33, 17, jade[4])
    px(img, 34, 14, jade[2])
    px(img, 34, 15, jade[1])
    # 3/4 top bevel & shading on angled lower L-arm
    px(img, 35, 16, jade[4])
    px(img, 36, 16, jade[5])
    px(img, 37, 17, jade[4])
    px(img, 34, 16, jade[3])
    px(img, 34, 17, jade[3])
    px(img, 35, 17, jade[3])
    px(img, 36, 17, jade[3])
    px(img, 33, 18, jade[2])
    rect_fill(draw, 34, 18, 36, 18, jade[1])
    rect_fill(draw, 37, 18, 37, 19, jade[1])

    return img


def draw_ritual_parasol():
    """32x48 px: Ceremonial saffron parasol spreads a shallow scalloped disk
    above a single red shaft anchored in a heavy octagonal bronze foot."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    saffron = RAMPS["orange"]
    red = RAMPS["red"]
    bronze = RAMPS["straw"]
    kuro = RAMPS["kuro"]
    asphalt = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under the octagonal bronze foot (y=42..46)
    rect_fill(draw, 11, 46, 20, 46, kuro[0])
    px(img, 10, 46, asphalt[1])
    px(img, 21, 46, kuro[1])
    rect_fill(draw, 9, 45, 10, 45, kuro[1])
    rect_fill(draw, 21, 45, 23, 45, kuro[0])
    rect_fill(draw, 23, 44, 24, 44, kuro[0])
    px(img, 25, 44, asphalt[1])
    rect_fill(draw, 25, 42, 26, 43, kuro[1])

    # 2. Heavy octagonal bronze foot (x=6..25, y=33..45)
    # 2a. Foreshortened 8-sided top plane (y=33..40)
    top_spans = {
        33: (11, 20),
        34: (9, 22),
        35: (7, 24),
        36: (6, 25),
        37: (6, 25),
        38: (7, 24),
        39: (9, 22),
        40: (11, 20),
    }
    oct_top_mask = set()
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            oct_top_mask.add((x, y))

    # Fill octagonal top plane with top-left to bottom-right bronze shading
    for (x, y) in oct_top_mask:
        if x + y < 48:
            px(img, x, y, bronze[4])
        elif x + y < 55:
            px(img, x, y, bronze[3])
        else:
            px(img, x, y, bronze[2])

    # Outer outline of top plane back & sides
    for x in range(11, 21):
        px(img, x, 33, bronze[0])
    for y, (x0, x1) in ((34, (9, 22)), (35, (7, 24)), (36, (6, 25)), (37, (6, 25))):
        px(img, x0, y, bronze[0])
        px(img, x0 + 1, y, bronze[0] if y in (34, 35) else bronze[4])
        px(img, x1, y, bronze[0])
        if y in (34, 35):
            px(img, x1 - 1, y, bronze[0])

    # 2b. Three chunky vertical front facets dropping 5px below the front octagonal top edges
    # Facet 1: Front-left angled vertical face (x=6..10, lit bronze[3])
    rect_fill(draw, 6, 36, 6, 41, bronze[0])
    for x, y_bevel in ((7, 38), (8, 38), (9, 39), (10, 39)):
        px(img, x, y_bevel, bronze[4])
        rect_fill(draw, x, y_bevel + 1, x, y_bevel + 4, bronze[3])
        px(img, x, y_bevel + 5, bronze[0])
    px(img, 7, 39, bronze[4])
    px(img, 10, 40, bronze[4])

    # Facet 2: Center flat vertical front face (x=11..20, y=40..45, medium bronze[2])
    rect_fill(draw, 11, 40, 15, 40, bronze[5])
    rect_fill(draw, 16, 40, 20, 40, bronze[4])
    rect_fill(draw, 11, 41, 20, 43, bronze[2])
    rect_fill(draw, 11, 41, 13, 42, bronze[3])
    # Recessed cast relief band on heavy front bronze face
    rect_fill(draw, 13, 42, 18, 42, bronze[1])
    rect_fill(draw, 13, 43, 17, 43, bronze[3])
    rect_fill(draw, 11, 44, 20, 44, bronze[1])
    rect_fill(draw, 11, 45, 20, 45, bronze[0])

    # Facet 3: Front-right angled vertical face (x=21..25, shaded dark bronze[1])
    for x, y_bevel in ((21, 39), (22, 39), (23, 38), (24, 38)):
        px(img, x, y_bevel, bronze[2])
        rect_fill(draw, x, y_bevel + 1, x, y_bevel + 4, bronze[1])
        px(img, x, y_bevel + 5, bronze[0])
    px(img, 24, 41, bronze[0])
    px(img, 24, 42, bronze[0])
    rect_fill(draw, 25, 36, 25, 41, bronze[0])

    # Cast shadow from shaft falling to the bottom-right across the octagonal top plane
    rect_fill(draw, 18, 36, 22, 38, bronze[1])
    px(img, 23, 37, bronze[1])

    # Raised bronze collar socket gripping the base of the shaft (x=12..19, y=35..38)
    rect_fill(draw, 12, 35, 19, 38, bronze[0])
    rect_fill(draw, 13, 35, 18, 35, bronze[3])
    rect_fill(draw, 13, 36, 14, 37, bronze[4])
    px(img, 13, 36, bronze[5])
    rect_fill(draw, 17, 36, 18, 37, bronze[1])

    # 3. Single red lacquered shaft (x=14..17, y=20..37) anchored in the bronze collar
    rect_fill(draw, 14, 20, 14, 36, red[0])
    rect_fill(draw, 17, 20, 17, 36, red[0])
    # Cylindrical lit left & shaded right core
    rect_fill(draw, 15, 24, 15, 36, red[4])
    rect_fill(draw, 16, 24, 16, 36, red[2])
    # Canopy overhang cast shadow at top of shaft (y=20..23)
    rect_fill(draw, 15, 20, 16, 22, red[1])
    px(img, 15, 23, red[2])
    px(img, 16, 23, red[1])
    # Front lip of bronze socket collar wrapping cleanly in front of shaft foot (y=37..38)
    px(img, 14, 37, bronze[4])
    px(img, 15, 37, bronze[4])
    px(img, 16, 37, bronze[2])
    px(img, 17, 37, bronze[1])
    rect_fill(draw, 13, 38, 18, 38, bronze[0])

    # 4. Shallow scalloped saffron parasol disk (x=1..30, y=3..20)
    # Explicit symmetric top & scalloped bottom bounds for 7 visible front/side scallops
    y_top = {
        1: 10, 2: 8, 3: 7, 4: 6, 5: 6, 6: 6, 7: 5, 8: 4, 9: 4, 10: 4,
        11: 4, 12: 3, 13: 3, 14: 3, 15: 3, 16: 3, 17: 3, 18: 3, 19: 3, 20: 4,
        21: 4, 22: 4, 23: 4, 24: 5, 25: 6, 26: 6, 27: 6, 28: 7, 29: 8, 30: 10,
    }
    y_bot = {
        1: 13,
        2: 15, 3: 16, 4: 16, 5: 15,
        6: 14,  # Notch 1
        7: 17, 8: 18, 9: 19, 10: 18, 11: 17,
        12: 16,  # Notch 2
        13: 18, 14: 19, 15: 20, 16: 20, 17: 19, 18: 18,
        19: 16,  # Notch 3
        20: 17, 21: 18, 22: 19, 23: 18, 24: 17,
        25: 14,  # Notch 4
        26: 15, 27: 16, 28: 16, 29: 15,
        30: 13,
    }

    canopy_mask = set()
    for x in range(1, 31):
        for y in range(y_top[x], y_bot[x] + 1):
            canopy_mask.add((x, y))

    # Shade shallow dome wedges around apex (15.5, 7.5) with top-left directional light
    apex_x, apex_y = 15.5, 7.5
    for (x, y) in canopy_mask:
        dx = (x - apex_x) / 14.5
        dy = (y - apex_y) / 12.5
        # Directional dot with top-left light vector (-0.75, -0.65)
        light = -0.75 * dx - 0.65 * dy
        if light > 0.36:
            col = saffron[5]
        elif light > 0.08:
            col = saffron[4]
        elif light > -0.25:
            col = saffron[3]
        elif light > -0.55:
            col = saffron[2]
        else:
            col = saffron[1]
        px(img, x, y, col)

    # Scallop valance rim shading (1-2px shallow front lip above bottom outline)
    for x in range(2, 30):
        yb = y_bot[x]
        if x < 13:
            px(img, x, yb - 1, saffron[3])
            if yb - 2 > y_top[x] + 1:
                px(img, x, yb - 2, saffron[4])
        elif x <= 18:
            px(img, x, yb - 1, saffron[2] if x >= 16 else saffron[3])
            px(img, x, yb - 2, saffron[4])
        else:
            px(img, x, yb - 1, saffron[1])
            if yb - 2 > y_top[x] + 1:
                px(img, x, yb - 2, saffron[2])

    # Radial ribs radiating from apex collar out to each scallop notch
    rib_targets = [
        (6, 13, saffron[2]),
        (12, 15, saffron[2]),
        (19, 15, saffron[1]),
        (25, 13, saffron[1]),
        (3, 9, saffron[4]),
        (28, 9, saffron[1]),
        (10, 4, saffron[4]),
        (21, 4, saffron[2]),
    ]
    for tx, ty, rcol in rib_targets:
        steps = max(abs(tx - 15), abs(ty - 7))
        for s in range(2, steps + 1):
            rx = int(round(15.5 + (tx - 15.5) * s / steps))
            ry = int(round(7.5 + (ty - 7.5) * s / steps))
            if (rx, ry) in canopy_mask:
                px(img, rx, ry, rcol)

    # Watertight 1px dark saffron outline around entire scalloped canopy disk
    _apply_4neighbor_outline(img, canopy_mask, saffron[0])

    # 5. Ceremonial bronze finial seated atop the shallow disk apex (x=13..18, y=1..8)
    # Base washer collar on canopy peak (y=6..8)
    rect_fill(draw, 13, 6, 18, 8, bronze[0])
    rect_fill(draw, 14, 6, 15, 7, bronze[4])
    rect_fill(draw, 16, 6, 17, 7, bronze[2])
    # Tiered bronze jewel knob & spire tip (y=1..5)
    rect_fill(draw, 14, 3, 17, 5, bronze[0])
    px(img, 15, 3, bronze[5])
    px(img, 15, 4, bronze[4])
    px(img, 16, 3, bronze[3])
    px(img, 16, 4, bronze[2])
    rect_fill(draw, 15, 1, 16, 2, bronze[0])
    px(img, 15, 2, bronze[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-stone-slipper-pair", (32, 16), draw_stone_slipper_pair()),
        ("fa-temple-bell-bench", (48, 32), draw_temple_bell_bench()),
        ("fa-ritual-parasol", (32, 48), draw_ritual_parasol()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()