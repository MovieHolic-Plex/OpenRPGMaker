import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}


def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_ellipse(draw, x0, y0, x1, y1, fill, outline=None):
    draw.ellipse([x0, y0, x1, y1], fill=fill, outline=outline)


def draw_px_list(img, coords, color):
    for x, y in coords:
        set_px(img, x, y, color)


def validate_sprite(img, name):
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: off-palette RGB ({r},{g},{b}) at ({x}, {y})")


def draw_upturned_rootball():
    # 32x32 px: A wheel of dark earth stands on edge at the end of a fallen trunk,
    # with thick snapped roots forking above it and a pale stone wedged in its front.
    # 3/4 top-down: Trunk lies behind/right in 3/4 view showing broad top bark plane & cut/broken end,
    # upright thick wheel of dark earth stands in front-left showing thick top rim plane (30%+ height)
    # and broad front circular/oval earth face, thick snapped roots fork out above & across top,
    # pale stone wedged tightly into the front face of the rootball.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    soil = PAL["soil"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    stone = PAL["stone"]
    moss = PAL["moss"]
    ink = PAL["ink"]

    # 1. Ground contact shadow (opaque dark pixels under trunk and rootball wheel)
    fill_ellipse(draw, 3, 25, 29, 30, fill=ink[0])
    fill_ellipse(draw, 5, 26, 23, 30, fill=darkwood[0])
    draw_px_list(img, [(2, 27), (2, 28), (30, 25), (29, 26)], ink[0])

    # 2. Fallen trunk extending behind/right from the back of the rootball (x=17..30, y=13..26)
    # Drawn in 3/4 view: top cylindrical plane (lit bark + moss patches) & front-right dark bark face
    trunk_poly = [
        (17, 15), (27, 13), (30, 15), (30, 22), (27, 25), (17, 26)
    ]
    draw.polygon(trunk_poly, fill=wood[2], outline=wood[0])

    # Top plane of fallen trunk (3/4 view clearly visible top bark surface, y=14..18)
    draw.polygon([(18, 15), (27, 14), (29, 16), (28, 19), (18, 20)], fill=wood[4])
    draw_px_list(img, [
        (19, 15), (20, 15), (21, 15), (22, 14), (23, 14), (24, 14), (25, 14), (26, 14),
        (20, 16), (21, 16), (23, 15), (24, 15), (25, 15), (27, 15)
    ], wood[5])
    # Highlight bark ridges on top-left of trunk
    draw_px_list(img, [(21, 14), (22, 15), (25, 14)], wood[6])
    # Moss patch sitting on top plane of fallen trunk
    draw_px_list(img, [(23, 15), (24, 15), (25, 16), (24, 16)], moss[3])
    draw_px_list(img, [(23, 14), (24, 14)], moss[4])
    draw_px_list(img, [(25, 17)], moss[1])

    # Front/lower bark side of fallen trunk (shaded darker)
    draw.polygon([(18, 20), (28, 19), (29, 22), (26, 24), (18, 25)], fill=wood[2])
    draw_px_list(img, [
        (19, 21), (20, 21), (22, 20), (23, 20), (25, 20), (26, 19),
        (21, 22), (24, 21), (27, 20)
    ], wood[3])
    draw_px_list(img, [
        (19, 24), (20, 24), (21, 24), (22, 24), (23, 24), (24, 23), (25, 23), (26, 23), (27, 22)
    ], wood[1])

    # Broken/splintered right end of trunk (x=27..30, y=15..23)
    draw_px_list(img, [(28, 16), (29, 17), (28, 18), (29, 19), (28, 20), (28, 21)], cedar[4])
    draw_px_list(img, [(29, 16), (29, 18), (29, 20)], cedar[5])
    draw_px_list(img, [(28, 17), (28, 19), (27, 21)], wood[3])
    # Re-enforce trunk outline in wood[0]
    draw_px_list(img, [
        (18, 14), (19, 14), (20, 14), (21, 13), (22, 13), (23, 13), (24, 13), (25, 13), (26, 13), (27, 13),
        (28, 14), (29, 14), (30, 15), (30, 16), (30, 17), (30, 18), (30, 19), (30, 20), (30, 21), (30, 22),
        (29, 23), (28, 24), (27, 24), (26, 25), (25, 25), (24, 25), (23, 25), (22, 25), (21, 26), (20, 26)
    ], wood[0])

    # 3. Wheel of dark earth standing on edge (x=3..22, y=8..29)
    # In 3/4 top-down: we see the thick top curved rim/thickness of the earth disk (y=8..15)
    # AND the broad front vertical/tilted earth wheel face (y=13..28).
    # Back/top thickness rim of the earth wheel
    fill_ellipse(draw, 4, 8, 22, 26, fill=soil[2], outline=soil[0])
    # Top plane of the thick earth wheel (lit from top-left, y=9..15)
    fill_ellipse(draw, 5, 9, 21, 17, fill=soil[3])
    draw_px_list(img, [
        (7, 10), (8, 10), (9, 9), (10, 9), (11, 9), (12, 9), (13, 9), (14, 10), (15, 10),
        (6, 11), (7, 11), (8, 11), (9, 10), (10, 10), (11, 10), (12, 10), (13, 11),
        (6, 12), (7, 12), (8, 12), (10, 11), (11, 11)
    ], soil[4])
    # Small clod highlights & moss tufts on top rim of earth wheel
    draw_px_list(img, [(8, 10), (9, 10), (11, 9)], soil[5])
    draw_px_list(img, [(14, 10), (15, 11), (16, 11)], moss[2])
    draw_px_list(img, [(14, 9), (15, 10)], moss[3])

    # Front face of the upright earth wheel (x=3..20, y=13..29)
    fill_ellipse(draw, 3, 12, 20, 29, fill=soil[1], outline=soil[0])
    # Rim ridge separating top earth plane from front ragged earth face
    draw_px_list(img, [
        (5, 14), (6, 13), (7, 13), (8, 12), (9, 12), (10, 12), (11, 12), (12, 12),
        (13, 13), (14, 13), (15, 14), (16, 14), (17, 15)
    ], soil[3])
    draw_px_list(img, [(6, 14), (7, 14), (9, 13), (10, 13), (12, 13)], soil[4])

    # Rich cloddy texture across front face of dark earth wheel (lit upper-left, deep shadow bottom-right)
    clods_mid = [
        (5, 16), (6, 15), (7, 15), (8, 15), (6, 17), (7, 16), (9, 15), (10, 14),
        (5, 19), (6, 18), (8, 17), (14, 16), (15, 16), (16, 17),
        (6, 21), (7, 20), (15, 19), (16, 20), (8, 24), (9, 24)
    ]
    draw_px_list(img, clods_mid, soil[2])
    clods_lit = [
        (6, 16), (7, 15), (9, 14), (5, 18), (7, 19), (14, 15)
    ]
    draw_px_list(img, clods_lit, soil[3])

    # Deep earth crevices & lower-right shadow on earth wheel
    crevices_dark = [
        (11, 16), (12, 17), (17, 18), (18, 19), (18, 20), (18, 21), (17, 22), (18, 22),
        (16, 24), (17, 24), (15, 25), (16, 25), (14, 26), (15, 26), (12, 27), (13, 27),
        (9, 27), (10, 27), (11, 27), (7, 26), (8, 26), (5, 23), (8, 18)
    ]
    draw_px_list(img, crevices_dark, darkwood[1])

    # Ragged organic silhouette bumps around earth wheel perimeter (outlined in soil[0])
    ragged_outer = [
        (2, 18), (2, 19), (2, 20), (2, 21),
        (3, 15), (3, 24), (4, 26), (6, 28), (16, 28), (21, 17), (21, 18), (22, 14), (22, 15)
    ]
    draw_px_list(img, ragged_outer, soil[0])
    draw_px_list(img, [(3, 18), (3, 19), (3, 20), (21, 15)], soil[2])

    # 4. Thick snapped roots forking above the rootball (y=1..13) and finer roots gripping the wheel
    # Left thick snapped root forking into two jagged tips (x=3..11, y=2..11)
    # Main left root trunk emerging from top-left of wheel
    left_root_fill = [
        (7, 10), (8, 10), (8, 9), (9, 9), (7, 9), (7, 8), (8, 8),
        (6, 7), (7, 7), (8, 7), (6, 6), (7, 6),
        # Left prong
        (5, 5), (6, 5), (4, 4), (5, 4), (4, 3),
        # Upper-mid prong
        (8, 5), (9, 5), (8, 4), (9, 4), (9, 3), (10, 2)
    ]
    # Outline left forked root with wood[0]
    for rx, ry in left_root_fill:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            set_px(img, rx + dx, ry + dy, wood[0])
    draw_px_list(img, left_root_fill, wood[3])
    # Top-left lighting on left forked root
    draw_px_list(img, [
        (7, 8), (6, 7), (6, 6), (5, 5), (4, 4), (8, 5), (8, 4), (9, 3)
    ], wood[5])
    draw_px_list(img, [(7, 9), (7, 7), (7, 6), (5, 4), (9, 4)], wood[4])
    # Pale snapped wood splinters at the broken tips!
    draw_px_list(img, [(3, 3), (4, 2)], cedar[5])
    set_px(img, 3, 2, cedar[6])
    draw_px_list(img, [(10, 2), (10, 1)], cedar[5])
    set_px(img, 9, 2, cedar[6])
    # Ensure snapped tips have dark wood outline on outer pixels without boxing splinter
    draw_px_list(img, [(2, 3), (3, 1), (4, 1), (5, 2), (9, 1), (10, 0), (11, 1), (11, 2)], wood[0])

    # Right-center tall thick snapped root forking into two branches (x=12..22, y=1..11)
    right_root_fill = [
        (13, 10), (14, 10), (15, 10),
        (13, 9), (14, 9), (15, 9),
        (14, 8), (15, 8), (16, 8),
        (14, 7), (15, 7), (16, 7),
        (15, 6), (16, 6),
        # Center-left high prong
        (14, 5), (15, 5), (14, 4), (13, 3), (14, 3), (13, 2),
        # Rightward fork prong
        (17, 5), (18, 5), (18, 4), (19, 4), (20, 4), (20, 3)
    ]
    for rx, ry in right_root_fill:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            set_px(img, rx + dx, ry + dy, wood[0])
    draw_px_list(img, right_root_fill, wood[3])
    # Shading & top-left highlight on right forked root
    draw_px_list(img, [
        (13, 9), (14, 8), (14, 7), (15, 6), (14, 5), (14, 4), (13, 3),
        (17, 5), (18, 4), (19, 4)
    ], wood[5])
    draw_px_list(img, [(14, 9), (15, 8), (15, 7), (15, 5), (18, 5)], wood[4])
    draw_px_list(img, [(15, 10), (15, 9), (16, 8), (16, 7), (16, 6), (20, 4)], wood[2])
    # Pale snapped wood splinters at broken tips
    draw_px_list(img, [(13, 2), (12, 1)], cedar[5])
    set_px(img, 13, 1, cedar[6])
    draw_px_list(img, [(20, 3), (21, 3)], cedar[5])
    set_px(img, 21, 2, cedar[6])
    draw_px_list(img, [
        (11, 1), (12, 0), (13, 0), (14, 1), (12, 2),
        (20, 2), (21, 1), (22, 2), (22, 3), (21, 4)
    ], wood[0])

    # Lower side snapped root jutting out on far left & surface roots embedded across front earth
    side_roots = [(2, 14), (3, 14), (4, 15), (5, 15)]
    for rx, ry in side_roots:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if img.getpixel((rx + dx, ry + dy))[3] == 0:
                set_px(img, rx + dx, ry + dy, wood[0])
    draw_px_list(img, [(3, 14), (4, 15), (5, 15)], wood[4])
    set_px(img, 2, 14, cedar[5])

    # Tendril roots lacing across the front earth wheel around the wedged stone
    draw_px_list(img, [
        (8, 13), (8, 14), (7, 15),
        (14, 13), (15, 14), (16, 15), (17, 16), (17, 17),
        (6, 22), (5, 23), (5, 24),
        (15, 22), (16, 23), (17, 23)
    ], wood[4])
    draw_px_list(img, [
        (9, 14), (16, 16), (6, 23), (15, 23)
    ], wood[2])

    # 5. Pale stone wedged tightly in the front of the dark earth wheel (x=8..15, y=16..23)
    # Drawn in 3/4 view with a bright pale top facet (y=17..19) and shaded front-right facets (y=19..22),
    # outlined in stone[0]/stone[1] and gripped by dark soil & root tendrils.
    # Deep socket shadow around wedged stone
    fill_ellipse(draw, 7, 16, 16, 24, fill=soil[0])

    stone_outline = [
        (9, 16), (10, 16), (11, 16), (12, 16), (13, 16),
        (8, 17), (14, 17),
        (7, 18), (15, 18),
        (7, 19), (15, 19),
        (7, 20), (15, 20),
        (8, 21), (15, 21),
        (8, 22), (14, 22),
        (9, 23), (10, 23), (11, 23), (12, 23), (13, 23)
    ]
    draw_px_list(img, stone_outline, stone[0])

    # Stone interior fill
    for sy in range(17, 23):
        x_start = 8 if sy in (18, 19, 20) else 9
        x_end = 14 if sy in (18, 19, 20, 21) else 13
        for sx in range(x_start, x_end + 1):
            set_px(img, sx, sy, stone[4])

    # Top-left bright plane of the pale stone (3/4 top facet)
    draw_px_list(img, [
        (9, 17), (10, 17), (11, 17), (12, 17), (13, 17),
        (8, 18), (9, 18), (10, 18), (11, 18), (12, 18), (13, 18),
        (8, 19), (9, 19), (10, 19), (11, 19)
    ], stone[5])
    # Brightest specular highlight on upper-left ridge of pale stone
    draw_px_list(img, [
        (9, 17), (10, 17), (11, 17),
        (9, 18), (10, 18)
    ], stone[6])

    # Front-right & lower shaded facets of the wedged stone
    draw_px_list(img, [
        (12, 19), (13, 19), (14, 18), (14, 19),
        (9, 20), (10, 20), (11, 20), (12, 20),
        (9, 21), (10, 21)
    ], stone[4])
    draw_px_list(img, [
        (13, 20), (14, 20),
        (11, 21), (12, 21), (13, 21), (14, 21),
        (9, 22), (10, 22), (11, 22)
    ], stone[3])
    draw_px_list(img, [
        (12, 22), (13, 22), (14, 21)
    ], stone[2])

    # Overlapping soil lip & fine root clawing slightly over edge of stone so it looks wedged in!
    draw_px_list(img, [(8, 17), (7, 21), (8, 22), (13, 23), (14, 22)], soil[1])
    draw_px_list(img, [(8, 16), (7, 17)], wood[3])
    set_px(img, 8, 17, wood[4])

    return img


def draw_cattail_tuft():
    # 16x32 px: Three stout brown cattail heads rise at uneven heights from spear-shaped
    # olive leaves, with a bent front leaf exposing the muddy base.
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    soil = PAL["soil"]
    wood = PAL["wood"]
    cha = PAL["cha"]
    cedar = PAL["cedar"]
    moss = PAL["moss"]
    straw = PAL["straw"]
    foliage = PAL["foliage"]
    ink = PAL["ink"]

    # 1. Ground contact shadow & exposed muddy base mound (x=2..14, y=25..30)
    # 3/4 top-down muddy clump at base with wet top plane & shaded front mud rim
    fill_ellipse(draw, 1, 27, 14, 31, fill=ink[0])
    fill_ellipse(draw, 2, 25, 13, 30, fill=soil[1], outline=soil[0])
    # Top plane of muddy base (visible in center-front because front leaf bends forward/aside)
    fill_ellipse(draw, 3, 25, 12, 28, fill=soil[2])
    draw_px_list(img, [(5, 26), (6, 26), (7, 25), (8, 26), (9, 26)], soil[3])
    # Wet mud glint highlights on top plane of exposed mud
    draw_px_list(img, [(6, 26), (7, 26)], soil[4])
    set_px(img, 6, 25, soil[5])
    # Dark mud front crevices
    draw_px_list(img, [(4, 29), (5, 29), (8, 29), (9, 29), (10, 29), (11, 28)], soil[0])

    # 2. Back spear-shaped olive leaves (moss & straw olive tones, outlined in moss[0])
    # Back-left tall spear leaf rising behind left cattail (x=1..5, y=10..26)
    back_left_leaf = [
        (2, 11),
        (2, 12), (3, 12),
        (1, 13), (2, 13), (3, 13),
        (1, 14), (2, 14), (3, 14),
        (1, 15), (2, 15), (3, 15),
        (2, 16), (3, 16), (4, 16),
        (2, 17), (3, 17), (4, 17),
        (2, 18), (3, 18), (4, 18),
        (3, 19), (4, 19), (5, 19),
        (3, 20), (4, 20), (5, 20),
        (3, 21), (4, 21), (5, 21),
        (4, 22), (5, 22),
        (4, 23), (5, 23),
        (4, 24), (5, 24),
        (4, 25), (5, 25)
    ]
    for lx, ly in back_left_leaf:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if 0 <= lx + dx < 16 and 0 <= ly + dy < 27:
                if img.getpixel((lx + dx, ly + dy))[3] == 0:
                    set_px(img, lx + dx, ly + dy, moss[0])
    draw_px_list(img, back_left_leaf, moss[2])
    draw_px_list(img, [
        (2, 11), (2, 12), (2, 13), (2, 14), (2, 15), (2, 16), (3, 17), (3, 18), (3, 19), (4, 20)
    ], moss[3])
    draw_px_list(img, [(2, 12), (2, 13), (2, 14)], moss[4])

    # Back-right spear leaf curving rightwards (x=10..14, y=12..26)
    back_right_leaf = [
        (14, 13),
        (13, 14), (14, 14),
        (13, 15), (14, 15),
        (12, 16), (13, 16), (14, 16),
        (12, 17), (13, 17),
        (11, 18), (12, 18), (13, 18),
        (11, 19), (12, 19), (13, 19),
        (11, 20), (12, 20),
        (10, 21), (11, 21), (12, 21),
        (10, 22), (11, 22),
        (10, 23), (11, 23),
        (10, 24), (11, 24),
        (10, 25), (11, 25)
    ]
    for lx, ly in back_right_leaf:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if 0 <= lx + dx < 16 and 0 <= ly + dy < 27:
                if img.getpixel((lx + dx, ly + dy))[3] == 0:
                    set_px(img, lx + dx, ly + dy, moss[0])
    draw_px_list(img, back_right_leaf, moss[2])
    draw_px_list(img, [
        (14, 13), (13, 14), (13, 15), (12, 16), (12, 17), (11, 18), (11, 19), (11, 20)
    ], moss[3])
    draw_px_list(img, [(13, 14), (12, 16)], moss[4])

    # Center-back olive blade behind stems (x=6..9, y=13..25)
    for y in range(14, 25):
        set_px(img, 7, y, moss[1])
        set_px(img, 8, y, moss[2])
    set_px(img, 8, 13, moss[0])

    # 3. Stems for the three cattails rising from the exposed muddy center
    # Cattail 1 (Center-tallest): x=7..8, head at y=3..11, spike at y=1..2
    # Cattail 2 (Left-medium): x=3..5, head at y=7..14, spike at y=5..6
    # Cattail 3 (Right-lowest): x=10..12, head at y=10..17, spike at y=8..9

    # Draw stalks from mud (y=25..26) up to heads
    # Stalk 1 (center, x=7..8, y=11..25)
    for y in range(11, 26):
        set_px(img, 7, y, moss[3])
        set_px(img, 8, y, moss[1])
    # Stalk 2 (left, x=4..5, y=14..26)
    for y in range(14, 26):
        sx = 4 if y < 21 else 5
        set_px(img, sx, y, moss[3])
        set_px(img, sx + 1, y, moss[0])
    # Stalk 3 (right, x=10..11, y=17..26)
    for y in range(17, 26):
        sx = 11 if y < 22 else 10
        set_px(img, sx - 1, y, moss[0])
        set_px(img, sx, y, moss[3])
        set_px(img, sx + 1, y, moss[1])

    # Helper to draw a stout 3/4 top-down brown cattail head (4px wide interior + 1px dark outline = 5px stout cylinder!)
    # Top-down 3/4 cue: distinct lighter circular top cap of the plush cylinder + top spike emerging from center of top plane!
    def draw_cattail_head(cx, top_y, bot_y, spike_len):
        # cx is left-center pixel of a 3px-wide inner cylinder (total width 5px: cx-1 .. cx+3)
        # Outline box with rounded caps in cha[0]
        for y in range(top_y + 1, bot_y):
            set_px(img, cx - 1, y, cha[0])
            set_px(img, cx + 3, y, cha[0])
        for x in range(cx, cx + 3):
            set_px(img, x, top_y, cha[0])
            set_px(img, x, bot_y, cha[0])

        # 3/4 Top plane of the stout cylindrical brown head (top_y+1 .. top_y+2)
        for x in range(cx, cx + 3):
            set_px(img, x, top_y + 1, cha[5])
            set_px(img, x, top_y + 2, cha[4])
        set_px(img, cx, top_y + 1, cha[6])  # top-left crown highlight

        # Plush cylindrical front body (top_y+3 .. bot_y-1)
        for y in range(top_y + 3, bot_y):
            set_px(img, cx, y, cha[4])      # lit left side
            set_px(img, cx + 1, y, cha[3])  # mid velvet brown center
            set_px(img, cx + 2, y, cha[1])  # shaded right side
            # Subtle velvety texture dither
            if (y - top_y) % 2 == 1:
                set_px(img, cx, y, cha[5])
            else:
                set_px(img, cx + 1, y, cha[2])

        # Bottom rounded shadow under plush head
        set_px(img, cx, bot_y - 1, cha[2])
        set_px(img, cx + 1, bot_y - 1, cha[1])
        set_px(img, cx + 2, bot_y - 1, cha[1])

        # Pale dry spike (spadix tip) emerging from center of the 3/4 top cap (cx+1, top_y+1 upwards)
        set_px(img, cx + 1, top_y + 1, straw[2])  # anchor hole in center of 3/4 top cap!
        for sy in range(top_y - spike_len, top_y + 1):
            if sy >= 0:
                set_px(img, cx + 1, sy, straw[4] if sy == top_y - spike_len else straw[3])
                # Crisp dark outline beside spike so it reads cleanly
                if img.getpixel((cx, sy))[3] == 0:
                    set_px(img, cx, sy, cha[0])
                if img.getpixel((cx + 2, sy))[3] == 0:
                    set_px(img, cx + 2, sy, cha[0])
        if top_y - spike_len - 1 >= 0:
            set_px(img, cx + 1, top_y - spike_len - 1, cha[0])

    # Draw the 3 stout brown cattail heads at uneven heights:
    # 1. Center tallest head: x=5..9 (cx=6), y=2..10, spike at y=1
    draw_cattail_head(cx=6, top_y=3, bot_y=11, spike_len=2)
    # 2. Left mid-height head: x=2..6 (cx=3), y=7..15, spike at y=5..6
    draw_cattail_head(cx=3, top_y=7, bot_y=15, spike_len=2)
    # 3. Right lowest head: x=9..13 (cx=10), y=10..18, spike at y=8..9
    draw_cattail_head(cx=10, top_y=10, bot_y=18, spike_len=2)

    # 4. Foreground spear-shaped olive leaves + bent front leaf exposing the muddy base!
    # Left-front upright spear leaf (x=2..5, y=18..26) framing left side of mud
    left_front_blade = [
        (2, 18), (2, 19), (3, 19), (2, 20), (3, 20), (3, 21), (4, 21),
        (3, 22), (4, 22), (4, 23), (5, 23), (4, 24), (5, 24), (4, 25), (5, 25), (4, 26)
    ]
    for lx, ly in left_front_blade:
        for dx, dy in [(-1, 0), (1, 0), (0, -1)]:
            if 0 <= lx + dx < 16 and 0 <= ly + dy < 28:
                if img.getpixel((lx + dx, ly + dy))[3] == 0:
                    set_px(img, lx + dx, ly + dy, moss[0])
    draw_px_list(img, left_front_blade, moss[3])
    draw_px_list(img, [(2, 18), (2, 19), (2, 20), (3, 21), (3, 22), (4, 23)], moss[4])
    set_px(img, 2, 17, moss[0])

    # Right-front upright spear leaf (x=11..14, y=19..26) framing right side of mud
    right_front_blade = [
        (14, 19), (13, 20), (14, 20), (13, 21), (14, 21), (12, 22), (13, 22),
        (12, 23), (13, 23), (11, 24), (12, 24), (11, 25), (12, 25), (11, 26)
    ]
    for lx, ly in right_front_blade:
        for dx, dy in [(-1, 0), (1, 0), (0, -1)]:
            if 0 <= lx + dx < 16 and 0 <= ly + dy < 28:
                if img.getpixel((lx + dx, ly + dy))[3] == 0:
                    set_px(img, lx + dx, ly + dy, moss[0])
    draw_px_list(img, right_front_blade, moss[2])
    draw_px_list(img, [(14, 19), (13, 20), (13, 21), (12, 22), (12, 23)], moss[3])
    set_px(img, 14, 18, moss[0])

    # BENT FRONT LEAF: rises slightly from center-left muddy base (x=6, y=26), bends sharply
    # forward and down-right across the lower front (creasing at y=23, drooping tip to x=13, y=29),
    # explicitly leaving the muddy base at x=5..10, y=25..28 exposed!
    # Rising stub from mud (x=6, y=24..26)
    draw_px_list(img, [(6, 24), (6, 25)], moss[2])
    # Sharp fold/knee of bent leaf in 3/4 view (broad bright top plane at the crease: x=6..10, y=22..24)
    bent_top_plane = [
        (6, 23), (7, 22), (8, 22), (9, 23),
        (7, 23), (8, 23), (9, 24), (10, 24),
        (10, 25), (11, 25), (11, 26), (12, 26), (12, 27), (13, 28)
    ]
    # Outline bent leaf cleanly with moss[0] so it pops over stems & mud edge
    bent_outline = [
        (5, 23), (6, 22), (7, 21), (8, 21), (9, 22), (10, 23), (11, 24), (12, 25), (13, 26), (13, 27), (14, 28),
        (13, 29), (12, 28), (11, 27), (10, 26), (9, 25), (8, 24), (7, 24), (6, 24)
    ]
    draw_px_list(img, bent_outline, moss[0])
    draw_px_list(img, bent_top_plane, moss[4])
    # Brightest olive highlight right at the 3/4 top bend crease!
    draw_px_list(img, [(7, 22), (8, 22), (8, 23), (9, 23)], moss[5])
    # Shaded underside/drooping spear tip of bent leaf
    draw_px_list(img, [(11, 26), (12, 27), (13, 28)], straw[3])
    set_px(img, 14, 29, moss[0])

    # Re-expose and highlight the muddy base pocket right below/beside the bent leaf (x=5..9, y=25..28)
    draw_px_list(img, [
        (5, 26), (6, 26), (7, 26), (8, 26), (9, 26),
        (5, 27), (6, 27), (7, 27), (8, 27), (9, 27),
        (6, 28), (7, 28), (8, 28)
    ], soil[2])
    draw_px_list(img, [(6, 26), (7, 26), (8, 26), (7, 27)], soil[3])
    set_px(img, 6, 27, soil[4])  # wet mud highlight right in exposed base
    draw_px_list(img, [(5, 28), (9, 28), (7, 29), (8, 29)], soil[1])

    return img


def draw_puffball():
    # 16x16 px: A single ivory puffball squats directly on the soil,
    # with a star-shaped split in its crown and ocher scales across its swollen front.
    # 3/4 top-down: squats low and fat directly on a dark soil patch (y=11..15),
    # plump swollen ivory body (x=2..13, y=2..13), top crown plane clearly visible (y=2..7, ~40% of height)
    # featuring an open 4/5-pointed star-shaped split revealing dark spore interior,
    # and distinct warm ocher scales/warts scattered across its swollen front belly (y=7..12).
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    soil = PAL["soil"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    straw = PAL["straw"]
    ink = PAL["ink"]

    # 1. Soil patch & contact shadow directly underneath squatting puffball (x=1..14, y=10..15)
    fill_ellipse(draw, 1, 11, 14, 15, fill=soil[0])
    fill_ellipse(draw, 1, 10, 14, 14, fill=soil[1], outline=soil[0])
    # Visible 3/4 soil rim around left, front, and right of puffball base
    draw_px_list(img, [
        (2, 11), (3, 11), (2, 12), (3, 13), (4, 13),
        (12, 12), (13, 12), (11, 13), (12, 13)
    ], soil[2])
    # Small lit soil crumbs on top-left of soil bed
    draw_px_list(img, [(2, 11), (3, 12), (13, 11)], soil[3])
    set_px(img, 2, 12, soil[4])
    # Deep contact shadow directly under swollen puffball belly (y=13..14)
    draw_px_list(img, [(5, 13), (6, 13), (7, 13), (8, 13), (9, 13), (10, 13)], ink[0])
    draw_px_list(img, [(4, 14), (5, 14), (6, 14), (7, 14), (8, 14), (9, 14), (10, 14), (11, 14)], soil[0])

    # 2. Swollen ivory puffball body (x=2..13, y=2..13)
    # Outlined in cream[0] (#5e4f5c) / kinari[0] (#6e5a6a) — darkest shade of its own ivory ramp!
    body_rows = {
        2: (5, 10),
        3: (3, 12),
        4: (2, 13),
        5: (2, 13),
        6: (1, 14),
        7: (1, 14),
        8: (1, 14),
        9: (1, 14),
        10: (2, 13),
        11: (2, 13),
        12: (4, 11),
    }

    # Draw outer silhouette outline in cream[0]
    for y, (x0, x1) in body_rows.items():
        for x in range(x0, x1 + 1):
            set_px(img, x, y, cream[0])
    # Top and bottom cap outline pixels
    for x in range(5, 11):
        set_px(img, x, 1, cream[0])
    set_px(img, 4, 2, cream[0])
    set_px(img, 11, 2, cream[0])
    for x in range(4, 12):
        set_px(img, x, 13, soil[0])  # sits directly squatted into soil

    # Fill interior of swollen puffball with 3/4 top-down ivory volume shading (cream[1..6])
    for y, (x0, x1) in body_rows.items():
        ix0 = x0 + 1 if y > 2 else x0
        ix1 = x1 - 1 if y > 2 else x1
        for x in range(ix0, ix1 + 1):
            # Top crown plane (y=2..6): brightly lit from top-left
            if y <= 5:
                if x <= 8:
                    col = cream[6]
                elif x <= 10:
                    col = cream[5]
                else:
                    col = cream[4]
            elif y == 6:
                if x <= 6:
                    col = cream[6]
                elif x <= 10:
                    col = cream[5]
                else:
                    col = cream[3]
            # Swollen front face (y=7..12): curves inward at base, shaded right & bottom
            elif y in (7, 8, 9):
                if x <= 4:
                    col = cream[5]
                elif x <= 8:
                    col = cream[4]
                elif x <= 11:
                    col = cream[3]
                else:
                    col = cream[2]
            elif y in (10, 11):
                if x <= 5:
                    col = cream[3]
                elif x <= 9:
                    col = cream[2]
                else:
                    col = cream[1]
            else:  # y == 12 (tucked under-belly touching soil)
                col = cream[1]
            set_px(img, x, y, col)

    # Extra creamy top-left rim highlights
    draw_px_list(img, [(4, 3), (5, 2), (6, 2), (7, 2), (3, 4), (3, 5), (2, 6), (2, 7)], cream[6])

    # 3. Star-shaped split in its 3/4 top crown (centered around x=7..8, y=4..5)
    # 5-ray / X+vertical star pore split open on the visible top plane:
    # Dark olive-brown gleba spore core + peeled pale ivory inner flaps around the star rays!
    star_core = [
        (7, 4), (8, 4),
        (7, 5), (8, 5)
    ]
    star_rays_dark = [
        (5, 3), (6, 3),         # top-left ray
        (9, 3), (10, 3),        # top-right ray
        (5, 6), (6, 5),         # front-left ray
        (9, 5), (10, 6),        # front-right ray
        (7, 2),                 # back-top ray
        (7, 6)                  # front-center tooth split
    ]
    draw_px_list(img, star_rays_dark, straw[1])
    draw_px_list(img, star_core, straw[0])  # deepest spore chamber in center of star
    set_px(img, 8, 4, soil[1])

    # Raised curled ivory star-flap lips bordering the split (makes the star tear super readable at 1x!)
    star_lips_bright = [
        (6, 2), (8, 2),
        (4, 3), (5, 4),
        (8, 3), (10, 4),
        (6, 6), (8, 6), (9, 6)
    ]
    draw_px_list(img, star_lips_bright, PAL["white"][6])
    # Subtle dusty olive spore rim inside split
    draw_px_list(img, [(6, 4), (9, 4), (8, 5)], straw[2])

    # 4. Ocher scales across its swollen front (y=7..11, x=3..12)
    # Warm golden-ocher warty scales (yellow[2..4] & orange[3..4]) sitting in staggered clusters
    # across the swollen front belly, each with a tiny dark underside shadow pixel for 3D relief!
    # Scale 1: prominent left-front ocher scale (x=4..5, y=8)
    draw_px_list(img, [(4, 8), (5, 8)], yellow[4])
    set_px(img, 4, 9, yellow[2])

    # Scale 2: center-upper front ocher scale right below star split (x=7..8, y=8)
    set_px(img, 7, 8, yellow[4])
    set_px(img, 8, 8, yellow[3])
    set_px(img, 8, 9, yellow[1])

    # Scale 3: right-front ocher scale in mid-shadow (x=10..11, y=8)
    set_px(img, 10, 8, yellow[3])
    set_px(img, 11, 8, yellow[2])
    set_px(img, 11, 9, yellow[1])

    # Scale 4: lower-left swollen belly scale (x=3, y=10)
    set_px(img, 3, 10, yellow[3])
    set_px(img, 3, 11, yellow[2])

    # Scale 5: lower-center-left plump scale (x=5..6, y=10)
    set_px(img, 5, 10, yellow[4])
    set_px(img, 6, 10, yellow[3])
    set_px(img, 6, 11, yellow[1])

    # Scale 6: lower-center-right scale (x=9, y=10)
    set_px(img, 9, 10, yellow[3])
    set_px(img, 9, 11, yellow[1])

    # Scale 7: far-left & far-right smaller warts on curved flanks
    set_px(img, 3, 7, yellow[4])
    set_px(img, 12, 9, yellow[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-upturned-rootball": (draw_upturned_rootball(), (32, 32)),
        "fa-cattail-tuft": (draw_cattail_tuft(), (16, 32)),
        "fa-puffball": (draw_puffball(), (16, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()