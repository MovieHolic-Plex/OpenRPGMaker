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
VALID_RGBS = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_granite_bunk_trundle() -> Image.Image:
    """48x32 px: Narrow granite bed with rust-red mattress and halfway-pulled trundle on two bronze rollers."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(483201)

    g = PAL["concrete"]      # granite ramp 0..6
    p = PAL["pavement"]      # deep stone shadow 0..6
    sh = PAL["asphalt"]      # floor contact shadow 0..2
    m = PAL["brick"]         # rust-red mattress 0..6
    cr = PAL["cream"]        # linen pillow 0..6
    bz = PAL["yellow"]       # bronze rollers 0..5

    # 1. Opaque floor contact shadow under main piers and trundle rollers
    fill_rect(img, 3, 22, 9, 23, sh[1])
    hline(img, 3, 8, 22, sh[0])
    fill_rect(img, 38, 22, 44, 23, sh[1])
    hline(img, 39, 44, 22, sh[0])
    fill_rect(img, 10, 27, 37, 29, sh[1])
    fill_rect(img, 11, 27, 36, 28, sh[0])
    hline(img, 13, 19, 30, sh[1])
    hline(img, 28, 34, 30, sh[1])
    hline(img, 14, 18, 29, sh[0])
    hline(img, 29, 33, 29, sh[0])

    # 2. Back granite rail (behind upper mattress)
    hline(img, 8, 39, 2, g[0])
    hline(img, 8, 39, 3, g[5])
    hline(img, 28, 39, 3, g[4])
    for sx in (11, 16, 22, 27, 33, 37):
        px(img, sx, 3, g[3])
    for sx in (13, 20, 30):
        px(img, sx, 3, g[6])
    hline(img, 8, 39, 4, g[2])

    # 3. Upper rust-red mattress & cream pillow (x=9..38, y=4..13)
    # Top plane of upper mattress (y=4..10)
    hline(img, 9, 38, 4, m[1])
    fill_rect(img, 9, 5, 38, 10, m[4])
    fill_rect(img, 16, 5, 30, 7, m[5])
    fill_rect(img, 33, 5, 38, 10, m[3])
    vline(img, 38, 5, 10, m[2])
    # Quilted tufts on upper mattress
    for tx, ty in ((19, 7), (25, 7), (31, 7), (22, 9), (28, 9), (34, 9)):
        px(img, tx, ty, m[2])
        px(img, tx + 1, ty, m[6] if tx < 30 else m[4])
    # Plump pillow on left of upper mattress (x=9..15, y=4..9)
    fill_rect(img, 9, 4, 15, 9, cr[4])
    hline(img, 10, 14, 4, cr[1])
    vline(img, 9, 5, 8, cr[2])
    vline(img, 15, 5, 8, cr[1])
    hline(img, 10, 14, 9, cr[2])
    fill_rect(img, 10, 5, 13, 7, cr[5])
    px(img, 11, 5, cr[6])
    px(img, 12, 5, cr[6])
    px(img, 10, 6, cr[6])
    px(img, 14, 8, cr[3])
    # Pillow cast shadow onto rust mattress
    vline(img, 16, 5, 9, m[2])
    hline(img, 9, 15, 10, m[2])
    # Front thickness face of upper mattress (y=11..13)
    hline(img, 9, 31, 11, m[5])
    hline(img, 32, 38, 11, m[4])
    hline(img, 9, 32, 12, m[3])
    hline(img, 33, 38, 12, m[2])
    hline(img, 9, 38, 13, m[0])

    # 4. Thick granite base rail & recessed trundle cavity (x=8..39, y=14..22)
    hline(img, 9, 28, 14, g[5])
    hline(img, 29, 38, 14, g[4])
    hline(img, 9, 29, 15, g[3])
    hline(img, 30, 38, 15, g[2])
    for sx in (11, 15, 21, 25, 31, 36):
        px(img, sx, 14, g[3])
        px(img, sx + 1, 15, g[1])
    for sx in (13, 19, 27):
        px(img, sx, 14, g[6])
    # Cavity top shadow lip & dark interior side slots
    hline(img, 9, 38, 16, p[0])
    fill_rect(img, 9, 17, 10, 22, PAL["ink"][0])
    fill_rect(img, 37, 17, 38, 22, PAL["ink"][0])
    vline(img, 9, 16, 22, g[0])
    vline(img, 38, 16, 22, p[0])

    # 5. Left Granite Headboard (x=2..8, y=1..22) - higher carved slab
    fill_rect(img, 2, 1, 8, 22, g[0])
    # Top plane (y=2..4) & front top bevel (y=5)
    fill_rect(img, 3, 2, 7, 4, g[5])
    hline(img, 3, 6, 2, g[6])
    px(img, 4, 3, g[3])
    px(img, 6, 4, g[4])
    hline(img, 3, 7, 5, g[6])
    px(img, 7, 5, g[5])
    # Front pillar face (y=6..21)
    fill_rect(img, 3, 6, 7, 21, g[3])
    vline(img, 3, 6, 21, g[4])
    vline(img, 7, 6, 21, g[2])
    # Carved recessed granite panel
    hline(img, 4, 6, 8, g[1])
    vline(img, 4, 8, 19, g[1])
    fill_rect(img, 5, 9, 6, 19, g[2])
    hline(img, 4, 6, 20, g[4])
    for sx, sy in ((3, 9), (5, 11), (6, 14), (5, 17), (3, 18), (7, 12)):
        px(img, sx, sy, g[5] if sx <= 5 else g[1])
    vline(img, 8, 4, 15, g[1])
    vline(img, 8, 16, 22, p[0])
    hline(img, 2, 8, 22, p[0])

    # 6. Right Granite Footboard (x=39..45, y=3..22) - slightly lower carved slab
    fill_rect(img, 39, 3, 45, 22, g[0])
    # Top plane (y=4..6) & front top bevel (y=7)
    fill_rect(img, 40, 4, 44, 6, g[4])
    hline(img, 40, 43, 4, g[5])
    px(img, 42, 5, g[3])
    px(img, 41, 6, g[5])
    hline(img, 40, 44, 7, g[5])
    px(img, 44, 7, g[4])
    # Front pillar face (y=8..21)
    fill_rect(img, 40, 8, 44, 21, g[2])
    vline(img, 40, 8, 21, g[3])
    vline(img, 44, 8, 21, g[1])
    hline(img, 41, 43, 10, g[1])
    vline(img, 41, 10, 19, g[1])
    hline(img, 41, 43, 20, g[3])
    for sx, sy in ((40, 11), (42, 13), (43, 16), (42, 18)):
        px(img, sx, sy, g[4] if sx <= 42 else g[1])
    vline(img, 39, 5, 15, g[1])
    vline(img, 39, 16, 22, p[0])
    vline(img, 45, 4, 22, p[0])
    hline(img, 39, 45, 22, p[0])

    # 7. Trundle Bed pulled halfway out (x=10..37, y=17..29)
    # Granite side cheeks of trundle emerging forward
    vline(img, 10, 17, 25, g[0])
    vline(img, 11, 17, 22, g[4])
    px(img, 11, 17, g[2])
    vline(img, 36, 17, 22, g[2])
    px(img, 36, 17, g[1])
    vline(img, 37, 17, 25, p[0])

    # Lower rust-red mattress top plane (x=12..35, y=17..22)
    hline(img, 12, 35, 17, m[1])  # cast shadow under upper base overhang
    hline(img, 12, 35, 18, m[3])
    fill_rect(img, 12, 19, 35, 21, m[4])
    fill_rect(img, 17, 19, 28, 20, m[5])
    fill_rect(img, 31, 18, 35, 21, m[3])
    # Small tucked cream pillow/sheet on trundle left
    fill_rect(img, 12, 18, 16, 20, cr[3])
    hline(img, 12, 16, 18, cr[1])
    hline(img, 12, 15, 19, cr[5])
    px(img, 13, 19, cr[6])
    vline(img, 17, 18, 20, m[2])
    # Quilted tufts & front piping of lower mattress
    for tx, ty in ((21, 20), (27, 20), (32, 20)):
        px(img, tx, ty, m[2])
        px(img, tx + 1, ty, m[6] if tx < 30 else m[4])
    hline(img, 12, 30, 22, m[3])
    hline(img, 31, 35, 22, m[2])

    # Trundle thick granite front fascia (x=10..37, y=23..26)
    hline(img, 11, 28, 23, g[5])
    hline(img, 29, 36, 23, g[4])
    px(img, 10, 23, g[0])
    px(img, 37, 23, g[0])
    fill_rect(img, 11, 24, 28, 25, g[3])
    fill_rect(img, 29, 24, 36, 25, g[2])
    vline(img, 10, 24, 26, g[0])
    vline(img, 37, 24, 26, p[0])
    # Granite speckles on trundle front
    for _ in range(10):
        sx = rng.randint(12, 35)
        sy = rng.randint(24, 25)
        if not (20 <= sx <= 27):
            px(img, sx, sy, g[4] if sx < 26 else g[1])
    # Carved recessed pull handle slot in center of trundle granite fascia
    hline(img, 21, 26, 24, p[0])
    hline(img, 21, 26, 25, g[1])
    px(img, 20, 24, g[2])
    px(img, 27, 24, g[4])
    hline(img, 10, 37, 26, p[0])

    # Two bronze rollers on bottom front of trundle (x=14..18 and x=29..33, y=26..29)
    for rx in (14, 29):
        # Bronze bracket housing at y=26
        px(img, rx, 26, bz[0])
        px(img, rx + 1, 26, bz[3])
        px(img, rx + 2, 26, bz[4])
        px(img, rx + 3, 26, bz[2])
        px(img, rx + 4, 26, bz[0])
        # Cylindrical bronze wheel at y=27..28
        vline(img, rx, 27, 28, bz[0])
        px(img, rx + 1, 27, bz[5])
        px(img, rx + 2, 27, bz[4])
        px(img, rx + 3, 27, bz[2])
        px(img, rx + 1, 28, bz[3])
        px(img, rx + 2, 28, bz[2])
        px(img, rx + 3, 28, bz[1])
        vline(img, rx + 4, 27, 28, bz[0])
        # Bottom wheel contact rim at y=29
        hline(img, rx + 1, rx + 3, 29, bz[0])

    return img


def draw_forge_mitt_armchair() -> Image.Image:
    """32x32 px: Oversized brown forge mitt forming a padded bucket chair on an iron base."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    sh = PAL["asphalt"]
    ir = PAL["steel"]
    kr = PAL["kuro"]
    lt = PAL["cha"]      # rich brown leather ramp 0..7
    cf = PAL["cedar"]    # heavy tan-brown gauntlet cuff trim 0..6

    # 1. Opaque floor contact shadow (y=27..30)
    fill_rect(img, 6, 28, 25, 29, sh[1])
    fill_rect(img, 8, 28, 23, 29, sh[0])
    hline(img, 5, 8, 30, sh[1])
    hline(img, 23, 26, 30, sh[1])
    hline(img, 9, 22, 27, sh[1])

    # 2. Forged Iron Base & Four Splayed Legs (y=22..29)
    # Back-left and back-right iron legs
    fill_rect(img, 9, 23, 10, 26, ir[0])
    px(img, 9, 24, ir[1])
    px(img, 9, 25, ir[1])
    fill_rect(img, 21, 23, 22, 26, ir[0])
    px(img, 21, 24, ir[1])
    # Under-cuff forged iron support ring & cross stretcher
    fill_rect(img, 7, 23, 24, 24, ir[0])
    hline(img, 8, 22, 23, ir[2])
    hline(img, 10, 18, 23, ir[3])
    hline(img, 9, 22, 25, ir[1])
    hline(img, 9, 22, 26, ir[0])
    # Iron rivets on frame
    px(img, 11, 23, ir[5])
    px(img, 20, 23, ir[4])
    # Front-left splayed iron leg
    for ly, lx in ((24, 7), (25, 6), (26, 6), (27, 5), (28, 5), (29, 5)):
        px(img, lx, ly, ir[0])
        px(img, lx + 1, ly, ir[3] if ly < 28 else ir[2])
        px(img, lx + 2, ly, ir[1])
        px(img, lx + 3, ly, ir[0])
    hline(img, 4, 8, 29, kr[0])
    px(img, 5, 29, ir[2])
    # Front-right splayed iron leg
    for ly, lx in ((24, 22), (25, 23), (26, 23), (27, 24), (28, 24), (29, 24)):
        px(img, lx, ly, ir[0])
        px(img, lx + 1, ly, ir[2])
        px(img, lx + 2, ly, ir[1])
        px(img, lx + 3, ly, ir[0])
    hline(img, 23, 27, 29, kr[0])
    px(img, 25, 29, ir[2])

    # 3. Oversized Brown Forge Mitt Domed Backrest & Right Bucket Wall (y=1..18, x=7..27)
    # Broad undivided forge-mitt finger hood silhouette
    draw.polygon(
        [(11, 1), (20, 1), (24, 4), (26, 9), (27, 13), (26, 18), (7, 18), (7, 9), (8, 4)],
        fill=lt[3],
        outline=lt[0],
    )
    # Thick 3/4 top rim of the mitt hood (lit from top-left)
    hline(img, 11, 20, 2, lt[6])
    hline(img, 9, 22, 3, lt[5])
    hline(img, 10, 18, 3, lt[6])
    hline(img, 8, 23, 4, lt[5])
    hline(img, 9, 15, 4, lt[6])
    px(img, 12, 2, lt[7])
    px(img, 13, 2, lt[7])
    # Welted perimeter seam separating top thickness from inner padded palm backrest
    hline(img, 10, 22, 5, lt[2])
    px(img, 9, 6, lt[2])
    px(img, 23, 6, lt[2])
    # Stitches along top welt
    for sx in (11, 14, 17, 20):
        px(img, sx, 4, lt[7])

    # Inner padded palm backrest (concave bucket interior y=6..15, x=9..23)
    fill_rect(img, 9, 6, 22, 14, lt[4])
    fill_rect(img, 10, 10, 22, 14, lt[3])
    fill_rect(img, 11, 12, 21, 14, lt[2])
    # Vertical heat-pad quilting seams characteristic of a heavy forge mitt
    for qx in (13, 17, 21):
        vline(img, qx, 6, 13, lt[1])
        if qx < 21:
            vline(img, qx + 1, 6, 11, lt[5])
    # Cross-stitching ticks on quilted channels
    for qx in (13, 17):
        px(img, qx, 8, lt[6])
        px(img, qx, 11, lt[5])

    # Right curved side of mitt (lower opposite edge curving forward around seat, x=22..27, y=9..18)
    fill_rect(img, 23, 10, 26, 17, lt[2])
    # Top 3/4 rim of right low arm edge (y=10..13)
    px(img, 23, 9, lt[4])
    px(img, 24, 9, lt[5])
    fill_rect(img, 23, 10, 25, 13, lt[4])
    vline(img, 24, 10, 12, lt[5])
    # Shaded outer-right flank
    vline(img, 26, 10, 17, lt[1])
    vline(img, 27, 12, 16, lt[0])
    px(img, 26, 9, lt[0])
    px(img, 26, 18, lt[0])
    vline(img, 22, 11, 16, lt[1])

    # 4. Padded Bucket Seat Cushion (visible 3/4 top plane nestled in mitt, x=8..23, y=14..19)
    hline(img, 9, 22, 14, lt[1])  # deep back-of-seat crease
    fill_rect(img, 9, 15, 22, 18, lt[4])
    fill_rect(img, 11, 15, 19, 17, lt[5])
    hline(img, 12, 17, 15, lt[6])
    hline(img, 19, 22, 17, lt[3])
    hline(img, 10, 21, 18, lt[3])
    # Central seat tuft dimple
    px(img, 15, 16, lt[2])
    px(img, 16, 16, lt[2])
    px(img, 16, 17, lt[6])

    # 5. Oversized Thumb Making One High Left Arm (x=2..10, y=5..19)
    # Distinct bulbous padded thumb rising high on viewer's left and wrapping forward
    draw.polygon(
        [(4, 5), (7, 5), (9, 7), (10, 12), (10, 18), (5, 18), (3, 15), (2, 10), (2, 7)],
        fill=lt[4],
        outline=lt[0],
    )
    # Thumb rounded top plane (y=6..10, brightly lit from top-left)
    fill_rect(img, 3, 6, 7, 10, lt[5])
    fill_rect(img, 4, 6, 6, 8, lt[6])
    px(img, 4, 6, lt[7])
    px(img, 5, 6, lt[7])
    px(img, 4, 7, lt[7])
    # Inner thumb-webbing seam separating high thumb arm from backrest & seat
    vline(img, 9, 8, 13, lt[0])
    vline(img, 10, 13, 17, lt[0])
    vline(img, 8, 8, 15, lt[2])
    vline(img, 9, 14, 17, lt[1])
    # Cylindrical front/outer shading of thumb arm wrapping forward
    vline(img, 3, 8, 14, lt[5])
    fill_rect(img, 4, 11, 7, 16, lt[4])
    fill_rect(img, 6, 14, 8, 17, lt[3])
    # Heavy leather welt stitching curving down thumb front
    for sx, sy in ((5, 9), (6, 11), (6, 13), (7, 15)):
        px(img, sx, sy, lt[6])

    # 6. Wide Open Gauntlet Cuff Framing the Seat (x=4..26, y=17..23)
    # Dark open mouth gap between cushion and flared cuff collar so cuff reads as open
    hline(img, 8, 23, 19, lt[0])
    px(img, 6, 17, lt[0])
    px(img, 7, 18, lt[0])
    px(img, 24, 18, lt[0])
    px(img, 25, 17, lt[0])

    # Flared thick gauntlet cuff wrapping left, front, and right around seat opening
    # Left cuff wing (x=4..8, y=17..22)
    fill_rect(img, 5, 18, 8, 21, cf[4])
    vline(img, 4, 17, 21, lt[0])
    px(img, 5, 17, cf[6])
    px(img, 6, 18, cf[6])
    px(img, 7, 19, cf[6])
    hline(img, 5, 8, 22, lt[0])

    # Front curved cuff band (x=8..23, y=20..23)
    hline(img, 8, 17, 20, cf[6])   # bright rolled top lip of open cuff
    hline(img, 18, 23, 20, cf[5])
    fill_rect(img, 8, 21, 17, 22, cf[4])
    fill_rect(img, 18, 21, 23, 22, cf[3])
    hline(img, 9, 22, 22, cf[2])
    hline(img, 8, 23, 23, lt[0])

    # Right cuff wing (x=23..26, y=17..22)
    fill_rect(img, 23, 18, 25, 21, cf[2])
    vline(img, 26, 17, 21, lt[0])
    px(img, 25, 17, cf[4])
    px(img, 24, 18, cf[5])
    px(img, 23, 19, cf[5])
    hline(img, 23, 25, 22, lt[0])

    # Gauntlet cuff stitching & V-split wrist gusset with iron rivet on front-right
    for sx in (7, 10, 13, 16, 21, 24):
        sy = 21 if 8 <= sx <= 22 else 19
        px(img, sx, sy, cf[6] if sx < 18 else cf[4])
    # Characteristic gauntlet V-notch & rivet at x=18..19
    px(img, 18, 20, lt[0])
    px(img, 18, 21, lt[1])
    px(img, 19, 21, ir[5])  # bright iron rivet fastening cuff strap

    return img


def draw_octagonal_copper_bread_bin() -> Image.Image:
    """32x32 px: Low eight-sided copper bread bin on dark feet, lid tipped back, square loaf in front notch."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    sh = PAL["asphalt"]
    kr = PAL["kuro"]       # dark iron feet & hinges 0..7
    ak = PAL["aka"]        # copper darks & rose-gold speculars 0..7
    og = PAL["orange"]     # rich metallic copper 0..5
    fw = PAL["floorwood"]  # golden baked bread crust 0..5
    cr = PAL["cream"]      # soft square loaf crumb 0..6

    # 1. Opaque floor contact shadow (y=25..29)
    fill_rect(img, 6, 26, 25, 28, sh[1])
    fill_rect(img, 9, 26, 22, 28, sh[0])
    hline(img, 8, 11, 29, sh[1])
    hline(img, 20, 23, 29, sh[1])
    hline(img, 5, 7, 25, sh[1])
    hline(img, 24, 26, 25, sh[1])

    # 2. Tipped-Back Eight-Sided Copper Lid (y=1..11, x=5..26)
    # Small dark iron loop handle at top center of tipped lid
    hline(img, 14, 17, 1, kr[0])
    px(img, 14, 2, kr[0])
    px(img, 15, 1, kr[3])
    px(img, 16, 1, kr[2])
    px(img, 17, 2, kr[0])

    # Octagonal tipped-back lid silhouette
    lid_oct = [
        (11, 2), (20, 2),
        (25, 5), (25, 8),
        (21, 10), (10, 10),
        (6, 8), (6, 5),
    ]
    draw.polygon(lid_oct, fill=og[2], outline=ak[0])

    # Raised octagonal copper rim highlight on tipped lid
    hline(img, 11, 20, 3, ak[6])
    px(img, 9, 4, ak[6])
    px(img, 10, 3, ak[7])
    px(img, 7, 5, ak[6])
    px(img, 8, 4, ak[6])
    vline(img, 7, 5, 8, og[4])
    px(img, 21, 3, og[3])
    px(img, 22, 4, og[3])
    px(img, 23, 4, og[3])
    vline(img, 24, 5, 8, og[1])

    # Recessed octagonal underside panel of lid with diagonal metallic copper sheen
    lid_inner = [
        (11, 4), (20, 4),
        (23, 6), (23, 8),
        (20, 9), (11, 9),
        (8, 8), (8, 6),
    ]
    draw.polygon(lid_inner, fill=ak[3], outline=og[1])
    # Metallic copper sheen across inner lid panel
    for sx, sy in (
        (10, 5), (11, 5), (12, 5), (9, 6), (10, 6), (11, 6),
        (13, 6), (14, 6), (12, 7), (13, 7), (11, 8), (12, 8),
        (16, 5), (15, 6), (14, 7), (13, 8),
    ):
        px(img, sx, sy, og[3] if (sx + sy) % 2 == 0 else ak[5])
    px(img, 10, 5, og[4])
    px(img, 11, 5, ak[6])

    # Two dark iron hinge knuckles along back rim (y=10)
    fill_rect(img, 11, 10, 12, 11, kr[0])
    px(img, 11, 10, kr[3])
    fill_rect(img, 19, 10, 20, 11, kr[0])
    px(img, 19, 10, kr[2])

    # 3. Low Eight-Sided Copper Bin — Top Opening & Dark Interior (y=10..17, x=3..28)
    top_oct = [
        (10, 10), (21, 10),
        (28, 13), (28, 15),
        (21, 17), (10, 17),
        (3, 15), (3, 13),
    ]
    draw.polygon(top_oct, fill=og[0], outline=ak[0])

    # Inner copper back/side walls visible inside open bin
    inner_oct = [
        (10, 11), (21, 11),
        (26, 13), (26, 15),
        (21, 16), (10, 16),
        (5, 15), (5, 13),
    ]
    draw.polygon(inner_oct, fill=ak[1], outline=og[1])
    # Subtle warm copper reflection on inner right wall (receiving top-left light)
    fill_rect(img, 20, 12, 25, 15, og[1])
    fill_rect(img, 22, 13, 25, 14, ak[3])
    # Deep shadow on inner left wall
    fill_rect(img, 5, 12, 11, 15, ak[0])

    # Gleaming octagonal top copper rim (beveled lip around the 8 sides)
    hline(img, 10, 21, 10, og[3])
    px(img, 11, 10, kr[1])
    px(img, 19, 10, kr[1])
    # Back-left & left rim
    for rx, ry in ((8, 11), (9, 11), (6, 12), (7, 12), (4, 13), (5, 13), (4, 14)):
        px(img, rx, ry, ak[6])
    # Front-left diagonal rim (brightest specular edge)
    for rx, ry in ((4, 15), (5, 15), (6, 16), (7, 16), (8, 17), (9, 17)):
        px(img, rx, ry, ak[7] if rx < 8 else og[4])
    # Back-right & right rim
    for rx, ry in ((22, 11), (23, 11), (24, 12), (25, 12), (26, 13), (27, 13), (27, 14)):
        px(img, rx, ry, og[3])
    # Front-right diagonal rim
    for rx, ry in ((22, 17), (23, 17), (24, 16), (25, 16), (26, 15), (27, 15)):
        px(img, rx, ry, og[3] if rx < 25 else og[2])

    # 4. Three Visible Vertical Front Facets of the Low Octagonal Body (y=15..25)
    # Facet A: Front-left angled facet (x=4..9, y stepping down from left to right) — brightly lit
    for x in range(4, 10):
        y_top = 15 + (x - 4) // 2
        y_bot = 22 + (x - 4) // 2
        for y in range(y_top + 1, y_bot):
            col = og[4] if x in (5, 6) else (og[3] if x < 8 else ak[5])
            px(img, x, y, col)
        px(img, x, y_bot - 1, og[4])  # bottom rolled copper molding highlight
        px(img, x, y_bot, ak[0])      # bottom dark copper outline
    vline(img, 3, 13, 22, ak[0])      # far-left vertical octagon edge

    # Vertical corner ridge between front-left facet and front-center facet at x=10
    vline(img, 10, 17, 24, og[4])
    px(img, 10, 17, ak[7])
    px(img, 10, 25, ak[0])

    # Facet B: Front-center flat facet (x=10..21, y=17..25) with DEEP FRONT NOTCH (x=12..19, y=17..22)
    # Left & right front copper shoulders framing the deep notch
    fill_rect(img, 11, 18, 11, 24, og[2])
    px(img, 11, 17, og[4])
    px(img, 11, 24, og[3])
    px(img, 11, 25, ak[0])

    fill_rect(img, 20, 18, 21, 24, ak[4])
    vline(img, 21, 18, 24, og[2])
    hline(img, 20, 21, 17, og[3])
    hline(img, 20, 21, 24, og[3])
    hline(img, 20, 21, 25, ak[0])

    # Low copper sill underneath the deep front notch (x=12..19, y=23..25)
    hline(img, 12, 19, 23, og[3])
    hline(img, 12, 19, 24, og[2])
    hline(img, 12, 19, 25, ak[0])

    # Facet C: Front-right angled facet (x=22..27) — shaded away from top-left light
    for x in range(22, 28):
        y_top = 17 - (x - 22) // 2
        y_bot = 24 - (x - 22) // 2
        for y in range(y_top + 1, y_bot):
            col = og[1] if x < 26 else ak[2]
            px(img, x, y, col)
        px(img, x, y_bot - 1, ak[3])  # subtle bottom rim reflection
        px(img, x, y_bot, ak[0])      # bottom dark copper outline
    vline(img, 28, 13, 22, ak[0])     # far-right vertical octagon edge

    # 5. Four Dark Feet under Octagonal Corners (y=23..28)
    # Outer-left dark foot (x=4..6, y=23..25)
    fill_rect(img, 4, 23, 6, 25, kr[0])
    px(img, 5, 23, kr[2])
    px(img, 5, 24, kr[1])
    # Outer-right dark foot (x=25..27, y=23..25)
    fill_rect(img, 25, 23, 27, 25, kr[0])
    px(img, 26, 24, kr[1])
    # Front-left dark foot (x=8..10, y=25..28)
    fill_rect(img, 8, 25, 10, 28, kr[0])
    px(img, 9, 26, kr[3])
    px(img, 9, 27, kr[2])
    # Front-right dark foot (x=21..23, y=25..28)
    fill_rect(img, 21, 25, 23, 28, kr[0])
    px(img, 22, 26, kr[2])
    px(img, 22, 27, kr[1])

    # 6. One Square Loaf Protruding Forward Through the Deep Front Notch (x=12..19, y=10..22)
    # Loaf sits inside the bin (y=10..15) and protrudes forward out through the x=12..19 notch (y=16..22)
    # Top baked golden crust of the square Pullman loaf (x=12..19, y=10..15)
    hline(img, 13, 18, 10, fw[0])
    vline(img, 12, 11, 15, fw[0])
    vline(img, 19, 11, 15, fw[0])
    fill_rect(img, 13, 11, 18, 15, fw[4])
    fill_rect(img, 13, 11, 16, 13, fw[5])
    vline(img, 18, 11, 15, fw[3])
    # Subtle baked crust creases across top of loaf
    hline(img, 14, 17, 12, fw[4])
    hline(img, 14, 17, 14, fw[3])
    px(img, 14, 14, fw[4])

    # Protruding square front end of loaf (x=12..19, y=16..22) emerging past front notch
    # Notch edge bevel & loaf cast shadow onto notch sill
    vline(img, 11, 18, 22, ak[0])
    vline(img, 20, 18, 22, og[4])  # right inner edge of copper notch catches top-left light
    hline(img, 13, 19, 23, ak[0])  # overhang shadow from protruding loaf onto copper sill

    # Outer outline of protruding square loaf face
    vline(img, 12, 16, 21, fw[0])
    vline(img, 19, 16, 21, fw[0])
    hline(img, 13, 18, 22, fw[0])

    # Square golden crust border around front loaf face (x=13..18, y=16..21 -> 6x6 square)
    hline(img, 13, 17, 16, fw[5])
    px(img, 18, 16, fw[4])
    vline(img, 13, 17, 20, fw[4])
    vline(img, 18, 17, 20, fw[2])
    hline(img, 13, 18, 21, fw[2])
    px(img, 13, 21, fw[3])

    # Inner 4x4 square bread crumb face (x=14..17, y=17..20)
    fill_rect(img, 14, 17, 17, 20, cr[5])
    fill_rect(img, 14, 17, 15, 18, cr[6])
    px(img, 16, 18, cr[4])
    px(img, 15, 19, cr[4])
    px(img, 17, 19, cr[4])
    hline(img, 15, 17, 20, cr[3])
    px(img, 14, 20, cr[4])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-granite-bunk-trundle", 48, 32, draw_granite_bunk_trundle),
        ("fa-forge-mitt-armchair", 32, 32, draw_forge_mitt_armchair),
        ("fa-octagonal-copper-bread-bin", 32, 32, draw_octagonal_copper_bread_bin),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()