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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in shades] for ramp, shades in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for shades in PAL.values() for c in shades
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def put_points(
    img: Image.Image,
    pts: list[tuple[int, int]],
    color: tuple[int, int, int, int],
) -> None:
    for x, y in pts:
        px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def draw_rhubarb_leaf_skeleton() -> Image.Image:
    """
    32x16 px 3/4 top-down sprite:
    Broad flat-lying rhubarb leaf on dark soil whose soft tissue has mostly rotted away
    into a high-contrast lace of pale forked ribs and fine cross-veins, with a fleshy
    crimson-red rhubarb stalk at its cordate base and one small folded ochre remnant lobe.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    soil = PAL["soil"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    maple = PAL["maple"]
    aka = PAL["aka"]

    # 1. Dark soil patch & contact shadow directly beneath the skeletonized leaf
    draw.polygon(
        [
            (7, 3), (11, 2), (18, 2), (24, 3), (28, 5), (30, 7),
            (29, 10), (26, 13), (20, 15), (11, 15), (7, 13), (6, 10), (6, 5),
        ],
        fill=soil[0],
    )
    draw.polygon(
        [
            (8, 4), (12, 3), (18, 3), (24, 4), (27, 6), (28, 8),
            (26, 11), (22, 13), (11, 13), (8, 11), (8, 5),
        ],
        fill=soil[1],
    )
    # Subtle warm soil crumbs visible through the largest rotted inter-rib gaps and lower soil rim
    put_points(
        img,
        [(11, 4), (12, 5), (18, 5), (11, 10), (12, 11), (17, 11), (14, 14), (22, 14), (25, 13)],
        soil[2],
    )
    put_points(img, [(15, 14), (23, 14)], soil[3])

    # Contact shadow under the red stalk on the left
    draw.line([(2, 13), (6, 12)], fill=soil[0], width=1)
    put_points(img, [(3, 13), (4, 13), (5, 12)], soil[0])

    # 2. Outer dark ramp outline of the pale skeleton leaf perimeter (straw[0] / cream[0])
    upper_outline = [
        (6, 4), (7, 2), (8, 2), (9, 1), (10, 1), (11, 1), (12, 1), (13, 1),
        (14, 2), (16, 1), (17, 1), (18, 1), (19, 1), (20, 1), (21, 2), (22, 2),
        (23, 2), (24, 3), (25, 3), (26, 4), (27, 4), (28, 5), (29, 6), (30, 7),
    ]
    put_points(img, upper_outline, straw[0])
    put_points(img, [(5, 4), (5, 5), (6, 6), (6, 11), (6, 12), (7, 13), (8, 14), (9, 14)], cream[0])
    lower_outline = [
        (10, 14), (11, 14), (12, 14), (13, 14), (14, 14), (16, 14), (17, 14),
        (18, 14), (19, 14), (26, 12), (27, 11), (28, 10), (29, 9), (30, 8),
    ]
    put_points(img, lower_outline, straw[0])

    # 3. Scalloped lacy marginal vein around the cordate rhubarb leaf (with tiny decayed gaps)
    upper_margin_bright = [
        (7, 3), (8, 3), (9, 2), (10, 2), (11, 2), (12, 2), (13, 2),
        (16, 2), (17, 2), (18, 2), (19, 2), (20, 2),
        (22, 3), (23, 3), (24, 4), (25, 4), (27, 5), (28, 6), (29, 7),
    ]
    put_points(img, upper_margin_bright, cream[4])
    put_points(img, [(9, 2), (10, 2), (17, 2), (18, 2)], cream[5])
    # Cordate basal lobes curving back around the stalk insertion
    put_points(img, [(6, 4), (6, 5), (7, 6)], cream[5])
    put_points(img, [(7, 10), (7, 11), (7, 12), (8, 13)], cream[4])
    # Tattered lower marginal vein
    put_points(
        img,
        [(9, 13), (10, 13), (11, 13), (12, 13), (13, 13), (16, 13), (17, 13), (18, 13), (19, 13)],
        cream[4],
    )
    put_points(img, [(14, 13), (26, 11), (27, 10), (28, 9), (29, 8)], straw[3])

    # 4. Fine tertiary lace cross-veins (delicate 1px reticulate threads over dark soil)
    lace_threads_dim = [
        (9, 5), (11, 3), (14, 3), (15, 3), (19, 4), (21, 3), (23, 5), (26, 6),
        (9, 11), (13, 12), (15, 9), (18, 11), (23, 9), (25, 10),
    ]
    put_points(img, lace_threads_dim, straw[2])
    lace_threads_mid = [
        (10, 3), (13, 4), (19, 3), (24, 5), (26, 5),
        (10, 12), (12, 12), (18, 12), (25, 9),
    ]
    put_points(img, lace_threads_mid, straw[3])

    # 5. Stout forked primary lateral ribs + 1px cast shadow (soil[0]) immediately beneath/right
    # Upper Rib 1 (basal lobe fork)
    put_points(img, [(9, 6), (8, 5), (8, 4), (9, 4)], cream[5])
    px(img, 9, 5, soil[0])

    # Upper Rib 2 (stout central-left forked rib)
    put_points(img, [(13, 6), (14, 5), (15, 4), (16, 3)], cream[5])
    put_points(img, [(14, 4), (17, 3)], cream[4])
    put_points(img, [(14, 6), (15, 5), (16, 4)], soil[0])

    # Upper Rib 3 (stout central-right forked rib)
    put_points(img, [(19, 6), (20, 5), (21, 4), (22, 3)], cream[5])
    put_points(img, [(22, 5), (23, 4)], cream[4])
    put_points(img, [(20, 6), (21, 5), (22, 4)], soil[0])

    # Upper Rib 4 (distal rib near tip)
    put_points(img, [(24, 6), (25, 5), (27, 5)], cream[4])

    # Lower Rib 1 (basal lower fork)
    put_points(img, [(9, 9), (8, 10), (8, 11), (9, 12)], cream[5])
    px(img, 9, 10, soil[0])

    # Lower Rib 2 (stout central-left lower forked rib)
    put_points(img, [(13, 9), (14, 10), (15, 11), (16, 12)], cream[5])
    put_points(img, [(13, 10), (12, 11), (17, 12)], cream[4])
    put_points(img, [(14, 9), (15, 10), (16, 11)], soil[0])

    # Lower Rib 3 (stout rib feeding into the curled ochre lobe)
    put_points(img, [(18, 9), (19, 10), (20, 11)], cream[5])
    put_points(img, [(19, 9), (20, 9)], soil[0])

    # Lower Rib 4 (distal lower rib)
    put_points(img, [(24, 8), (25, 9), (26, 10)], cream[4])

    # 6. Stout central midrib running from red stalk base across to apex (x=9..29, y=7..8)
    # Reddish-ochre transition at base of midrib
    px(img, 9, 7, aka[6])
    px(img, 9, 8, aka[4])
    px(img, 10, 7, cream[5])
    px(img, 10, 8, aka[5])
    # Thick pale ivory midrib tapering toward tip
    for x in range(11, 18):
        px(img, x, 7, cream[6])
        px(img, x, 8, cream[3])
    for x in range(18, 23):
        px(img, x, 7, cream[5])
        px(img, x, 8, straw[3])
    for x in range(23, 28):
        px(img, x, 7, cream[5])
        px(img, x, 8, soil[0])
    px(img, 28, 7, cream[4])

    # 7. One compact intact ochre remnant lobe folded upward toward viewer at front-right (x=20..25, y=10..13)
    put_points(img, [(21, 10), (22, 10), (23, 10)], straw[5])
    px(img, 24, 10, cedar[5])
    px(img, 25, 10, cedar[0])
    put_points(img, [(20, 11), (21, 11)], cedar[5])
    put_points(img, [(22, 11), (23, 11)], cedar[4])
    px(img, 24, 11, cedar[3])
    px(img, 25, 11, cedar[0])
    put_points(img, [(20, 12), (21, 12)], cedar[3])
    put_points(img, [(22, 12), (23, 12)], cedar[2])
    px(img, 24, 12, cedar[1])
    px(img, 25, 12, cedar[0])
    put_points(img, [(20, 13), (21, 13), (22, 13), (23, 13), (24, 13)], cedar[0])

    # 8. Fleshy crimson-red rhubarb stalk (petiole) at the cordate base (x=1..8, y=6..12)
    # Dark red-plum outline (maple[0])
    stalk_outline = [
        (1, 9), (1, 10), (1, 11),
        (2, 8), (2, 12),
        (3, 8), (3, 12),
        (4, 7), (4, 11),
        (5, 7), (5, 11),
        (6, 6), (6, 10),
        (7, 6), (7, 10),
        (8, 6), (8, 9),
    ]
    put_points(img, stalk_outline, maple[0])
    # Top-left glossy highlight ridge (red[5] / red[4])
    put_points(img, [(2, 9), (3, 9), (4, 8), (5, 8), (6, 7), (7, 7)], red[5])
    put_points(img, [(2, 10), (4, 9), (6, 8), (8, 7)], red[4])
    # Mid crimson cylinder body (red[3] / red[2])
    put_points(img, [(3, 10), (5, 9), (7, 8), (8, 8)], red[3])
    # Shaded lower side of stalk (red[1] / red[2])
    put_points(img, [(2, 11), (3, 11), (4, 10), (5, 10), (6, 9), (7, 9)], red[1])

    return img


def draw_meadow_poppy_cup() -> Image.Image:
    """
    32x32 px 3/4 top-down sprite:
    A vivid red-orange meadow poppy blown inside-out upward like a deep ruffled cup
    on an arching wind-bent green stem above a low knot of jagged blue-green leaves,
    with separated fanning black stamens clearly visible inside the open cup.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    maple = PAL["maple"]
    orange = PAL["orange"]
    foliage = PAL["foliage"]
    green = PAL["green"]
    moss = PAL["moss"]
    teal = PAL["teal"]
    midori = PAL["midori"]
    ink = PAL["ink"]
    kuro = PAL["kuro"]

    # 1. Ground contact shadow beneath the low blue-green leaf knot and low-hanging bloom
    draw.polygon(
        [(5, 28), (9, 27), (26, 27), (29, 28), (27, 30), (10, 30), (6, 29)],
        fill=midori[0],
    )
    draw.polygon(
        [(9, 28), (25, 28), (24, 29), (11, 29)],
        fill=foliage[0],
    )

    # 2. Low knot of jagged blue-green poppy leaves (teal + midori ramps)
    # Back-left tufted leaf lobe
    draw.polygon(
        [(7, 23), (9, 20), (12, 21), (14, 20), (16, 23), (12, 25)],
        fill=midori[2],
        outline=teal[0],
    )
    put_points(img, [(9, 21), (10, 22), (13, 21), (14, 22)], teal[2])
    px(img, 10, 21, midori[4])

    # Back-right tufted leaf lobe behind stem base
    draw.polygon(
        [(17, 23), (19, 20), (22, 21), (24, 20), (25, 23), (21, 25)],
        fill=midori[2],
        outline=teal[0],
    )
    put_points(img, [(19, 21), (20, 22), (23, 21)], midori[3])

    # Left spreading serrated blue-green leaf
    draw.polygon(
        [(4, 26), (6, 24), (8, 25), (10, 23), (15, 24), (15, 27), (11, 28), (7, 28)],
        fill=teal[2],
        outline=teal[0],
    )
    put_points(img, [(6, 25), (7, 25), (10, 24), (11, 24), (12, 25)], teal[3])
    put_points(img, [(7, 26), (9, 26), (11, 26), (13, 25)], teal[4])  # pale blue-green midrib
    put_points(img, [(6, 27), (8, 27), (10, 27), (12, 27)], teal[1])

    # Right spreading serrated blue-green leaf
    draw.polygon(
        [(18, 24), (23, 23), (25, 25), (27, 24), (29, 26), (27, 28), (22, 28), (18, 27)],
        fill=midori[3],
        outline=teal[0],
    )
    put_points(img, [(21, 24), (22, 24), (23, 24), (26, 25)], teal[2])
    put_points(img, [(20, 25), (22, 26), (24, 26), (26, 26)], midori[5])  # midrib highlight
    put_points(img, [(21, 27), (23, 27), (25, 27), (27, 27)], teal[1])

    # Front-center knotted leaf rosette
    draw.polygon(
        [(10, 27), (12, 24), (15, 25), (17, 23), (20, 25), (22, 27), (19, 29), (13, 29)],
        fill=teal[2],
        outline=teal[0],
    )
    put_points(img, [(12, 25), (13, 25), (17, 24), (18, 25)], teal[4])
    put_points(img, [(13, 26), (14, 26), (16, 25), (17, 26), (19, 26)], teal[3])
    put_points(img, [(15, 26), (16, 27)], midori[5])
    put_points(img, [(12, 28), (14, 28), (15, 28), (17, 28), (18, 28), (20, 28)], teal[1])

    # 3. Wind-bent arching green stem rising from the leaf knot (19,24), arching right (28,14),
    #    bending over (25,10) and drooping down-left into the flower's upturned calyx (14,19)
    stem_center = [
        (19, 24), (21, 23), (23, 22), (25, 20), (27, 18), (28, 16), (28, 14),
        (28, 12), (27, 11), (25, 10), (24, 11), (23, 12), (22, 14), (21, 16),
        (19, 18), (17, 19), (15, 19),
    ]
    # Stem dark outline (3px thick silhouette)
    for sx, sy in stem_center:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1)]:
            px(img, sx + dx, sy + dy, foliage[0])
    # Stem shaded underside / right edge
    for sx, sy in stem_center:
        px(img, sx + 1, sy, foliage[1])
        px(img, sx, sy + 1, foliage[1])
    # Stem mid-green core
    for sx, sy in stem_center:
        px(img, sx, sy, foliage[3])
    # Stem sunlit top-left highlight edge
    stem_highlights = [
        (20, 23), (22, 22), (24, 20), (26, 18), (27, 16), (27, 14), (27, 12),
        (26, 10), (25, 10), (24, 10), (23, 11), (22, 13), (21, 15), (19, 17), (17, 18),
    ]
    put_points(img, stem_highlights, foliage[5])
    put_points(img, [(25, 11), (24, 12), (20, 17), (18, 18)], green[3])

    # 4. Wind-flipped red poppy flower cup (x=2..20, y=2..19)
    # 4a. Back petals forming the open upper concave bowl of the cup (y=2..12)
    # Left back petal
    draw.polygon(
        [(3, 7), (4, 4), (6, 2), (9, 2), (11, 4), (12, 11), (4, 11)],
        fill=red[2],
        outline=red[0],
    )
    # Right back petal overlapping slightly at x=11
    draw.polygon(
        [(11, 4), (13, 3), (17, 3), (19, 5), (20, 8), (19, 12), (11, 12)],
        fill=red[2],
        outline=red[0],
    )
    # Ruffled upper back rim highlights & concave bowl gradient (no dark bullseye)
    put_points(img, [(6, 3), (7, 3), (8, 3), (9, 3)], orange[4])
    put_points(img, [(5, 4), (10, 4), (13, 4), (14, 4), (15, 4), (16, 4)], red[4])
    put_points(img, [(17, 4), (18, 5)], orange[3])
    # Upper concave inner petal wall
    for x in range(5, 11):
        px(img, x, 4, red[3])
        px(img, x, 5, red[3])
    for x in range(12, 19):
        px(img, x, 5, red[3])
        px(img, x, 6, red[2])
    # Subtle vertical crinkle folds on inner back petals
    put_points(img, [(7, 4), (7, 5), (7, 6)], orange[3])
    put_points(img, [(11, 5), (11, 6), (11, 7), (15, 6), (15, 7)], red[1])
    # Deeper shaded lower bowl wall (y=7..11) behind the stamens
    for y in range(7, 11):
        for x in range(5, 19):
            if y >= 9:
                px(img, x, y, maple[1])
            elif x >= 11:
                px(img, x, y, red[1])
            else:
                px(img, x, y, red[2])

    # 4b. Fanning cluster of 7 separated black stamens inside the open cup (x=5..17, y=4..11)
    # Separated by 1px columns of visible red petal wall so it reads as delicate filaments, never an eye
    stamen_stalks = [
        [(7, 10), (6, 8), (5, 7)],
        [(8, 10), (8, 8), (7, 6)],
        [(10, 11), (9, 8), (9, 6)],
        [(11, 11), (11, 8), (11, 6)],
        [(13, 11), (13, 9), (13, 7)],
        [(14, 11), (15, 9), (15, 7)],
        [(16, 11), (16, 9), (17, 8)],
    ]
    for stalk in stamen_stalks:
        for sx, sy in stalk:
            px(img, sx, sy, kuro[0])

    # Anther tips at staggered heights with subtle dark-violet/slate pollen glints
    put_points(img, [(5, 6), (9, 5), (11, 5), (15, 6)], ink[0])
    put_points(img, [(7, 5), (13, 6), (17, 7)], ink[1])
    put_points(img, [(9, 4), (13, 5)], ink[2])

    # Small olive-green poppy capsule crown tucked deep at the base behind the front petal rim
    put_points(img, [(11, 9), (12, 9)], moss[3])
    put_points(img, [(10, 10), (11, 10), (12, 10)], moss[2])

    # 4c. Front flipped-up petals sweeping upward to form the 3D exterior belly of the cup
    # Front-left petal (sunlit top-left side)
    draw.polygon(
        [(3, 7), (2, 10), (2, 13), (4, 16), (8, 17), (12, 17), (12, 11), (8, 10), (5, 9)],
        fill=red[3],
        outline=red[0],
    )
    # Front-right petal overlapping front-left petal along x=11..12
    draw.polygon(
        [(11, 11), (15, 11), (18, 10), (20, 8), (20, 12), (18, 15), (15, 17), (11, 17)],
        fill=red[2],
        outline=red[0],
    )

    # Restore crisp upper outer rim & ruffled front lip where front petals turn upward
    # Left front petal sunlit upper rim (separates dark interior + stamens from front face)
    put_points(img, [(3, 8), (4, 8), (5, 9), (6, 9)], orange[4])
    put_points(img, [(7, 10), (8, 10), (9, 10), (10, 11)], red[5])
    # Sunlit left-front rounded belly & vertical crinkled petal ribs
    for y in range(9, 15):
        for x in range(3, 11):
            if (x, y) not in [(3, 8), (4, 8), (5, 9), (6, 9), (7, 10), (8, 10), (9, 10), (10, 11)]:
                if y <= 13 and x <= 8:
                    px(img, x, y, red[4])
    put_points(img, [(4, 10), (4, 11), (4, 12), (7, 11), (7, 12), (7, 13)], red[5])
    put_points(img, [(5, 10), (5, 11), (6, 10)], orange[3])
    # Lower curve shading on front-left petal
    put_points(img, [(4, 15), (5, 15), (6, 15), (7, 15), (8, 15), (9, 15), (10, 15)], red[2])
    put_points(img, [(5, 16), (6, 16), (7, 16), (8, 16), (9, 16), (10, 16)], red[1])

    # Overlapping petal crease at x=11..12 and front-right ruffled rim
    put_points(img, [(11, 12), (11, 13), (11, 14), (11, 15), (11, 16)], red[1])
    put_points(img, [(12, 11), (13, 11), (14, 11), (15, 11)], red[4])
    put_points(img, [(16, 10), (17, 10), (18, 9), (19, 9)], red[5])
    # Front-right petal 3D volume shading (mid-red on left, deep crimson shadow on right/bottom)
    put_points(img, [(12, 12), (12, 13), (12, 14), (13, 12), (13, 13), (14, 12)], red[3])
    put_points(
        img,
        [
            (17, 12), (18, 12), (19, 11), (19, 12),
            (16, 13), (17, 13), (18, 13), (19, 13),
            (15, 14), (16, 14), (17, 14), (18, 14),
            (13, 15), (14, 15), (15, 15), (16, 15), (17, 15),
            (12, 16), (13, 16), (14, 16), (15, 16),
        ],
        red[1],
    )
    put_points(img, [(18, 13), (17, 14), (16, 15), (15, 16)], maple[1])

    # 4d. Wind-inverted base ruffle & green receptacle/calyx joining the bent stem (x=8..16, y=17..19)
    # Small reflexed petal cuffs blown backward around the calyx
    put_points(img, [(8, 18), (9, 19), (16, 19), (17, 18)], red[0])
    put_points(img, [(9, 18), (10, 18)], red[3])
    px(img, 16, 18, red[1])

    # Green calyx knob at base of inverted cup
    put_points(img, [(11, 19), (12, 20), (13, 20), (14, 20), (15, 20)], foliage[0])
    put_points(img, [(11, 18), (12, 18)], foliage[4])
    put_points(img, [(13, 18), (12, 19), (13, 19)], foliage[3])
    put_points(img, [(14, 18), (15, 18), (14, 19), (15, 19)], foliage[1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-rhubarb-leaf-skeleton", (32, 16), draw_rhubarb_leaf_skeleton()),
        ("fa-meadow-poppy-cup", (32, 32), draw_meadow_poppy_cup()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()