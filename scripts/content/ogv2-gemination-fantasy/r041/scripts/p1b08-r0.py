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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(draw: ImageDraw.ImageDraw, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    draw.point((x, y), fill=color)


def hline(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    draw.line([(x0, y), (x1, y)], fill=color)


def vline(draw: ImageDraw.ImageDraw, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    draw.line([(x, y0), (x, y1)], fill=color)


def rect(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=color)


def poly(draw: ImageDraw.ImageDraw, pts: list[tuple[int, int]], color: tuple[int, int, int, int]) -> None:
    draw.polygon(pts, fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: pure black #000000 forbidden at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_hunters_felt_hat_nest() -> Image.Image:
    """32x16 px: Three moss-green felt hats nest at a slant, broad uneven brims,
    pinched upper crown, and one rust-coloured feather."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    m = PAL["moss"]      # 0..5 moss felt
    w = PAL["wood"]      # 0..6 leather hatband
    r = PAL["orange"]    # 0..5 rust feather
    cr = PAL["cream"]    # 0..6 feather quill
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Soft opaque ground contact shadow under the bottom hat and tilted overhang
    hline(d, 7, 21, 15, ink[0])
    hline(d, 5, 6, 15, asp[1])
    hline(d, 22, 24, 15, asp[1])
    hline(d, 3, 5, 14, asp[1])
    hline(d, 24, 27, 14, asp[1])

    # --- HAT 1 (Bottom moss-green hat, broad uneven resting brim: x=2..25, y=10..14) ---
    # Upturned left wing & wavy front/right brim
    hline(d, 2, 4, 10, m[0])
    px(d, 2, 11, m[0])
    hline(d, 3, 4, 11, m[3])
    hline(d, 5, 7, 11, m[0])
    hline(d, 20, 24, 11, m[1])
    px(d, 25, 11, m[0])

    px(d, 2, 12, m[0])
    hline(d, 3, 6, 12, m[3])
    hline(d, 7, 10, 12, m[2])
    hline(d, 11, 19, 12, m[1])
    hline(d, 20, 24, 12, m[2])
    px(d, 25, 12, m[0])

    hline(d, 3, 4, 13, m[0])
    hline(d, 5, 8, 13, m[2])
    hline(d, 9, 13, 13, m[3])
    hline(d, 14, 17, 13, m[2])
    hline(d, 18, 20, 13, m[1])
    hline(d, 21, 24, 13, m[0])

    hline(d, 5, 20, 14, m[0])

    # --- HAT 2 (Middle moss-green hat, nested onto Hat 1 at a rightward slant: x=4..28, y=7..12) ---
    hline(d, 4, 7, 7, m[0])

    px(d, 4, 8, m[0])
    hline(d, 5, 7, 8, m[4])
    hline(d, 8, 10, 8, m[3])
    px(d, 11, 8, m[0])

    px(d, 4, 9, m[0])
    hline(d, 5, 8, 9, m[3])
    hline(d, 9, 12, 9, m[2])
    hline(d, 13, 22, 9, m[1])
    hline(d, 23, 26, 9, m[2])
    px(d, 27, 9, m[0])

    hline(d, 5, 7, 10, m[0])
    hline(d, 8, 15, 10, m[3])
    hline(d, 16, 21, 10, m[2])
    hline(d, 22, 26, 10, m[2])
    px(d, 27, 10, m[1])
    px(d, 28, 10, m[0])

    hline(d, 8, 12, 11, m[0])
    hline(d, 13, 18, 11, m[2])
    hline(d, 19, 21, 11, m[0])
    hline(d, 22, 26, 11, m[1])
    hline(d, 27, 28, 11, m[0])

    hline(d, 13, 18, 12, m[0])
    hline(d, 22, 26, 12, m[0])

    # --- HAT 3 (Top moss-green hat, nested at steeper slant with 3/4 brim + pinched crown) ---
    # Broad uneven 3/4 top-down brim of Hat 3 (x=6..30, y=3..9)
    hline(d, 9, 11, 3, m[0])
    hline(d, 22, 25, 3, m[0])

    hline(d, 6, 8, 4, m[0])
    hline(d, 9, 11, 4, m[3])
    hline(d, 23, 25, 4, m[2])
    hline(d, 26, 27, 4, m[0])

    px(d, 6, 5, m[0])
    hline(d, 7, 9, 5, m[4])
    hline(d, 10, 11, 5, m[3])
    hline(d, 23, 26, 5, m[2])
    hline(d, 27, 29, 5, m[0])

    px(d, 6, 6, m[0])
    hline(d, 7, 11, 6, m[3])
    hline(d, 23, 26, 6, m[3])
    hline(d, 27, 28, 6, m[2])
    hline(d, 29, 30, 6, m[0])

    hline(d, 7, 10, 7, m[0])
    hline(d, 11, 15, 7, m[4])
    hline(d, 16, 20, 7, m[3])
    hline(d, 21, 28, 7, m[2])
    px(d, 29, 7, m[1])
    px(d, 30, 7, m[0])

    hline(d, 11, 15, 8, m[0])
    hline(d, 16, 21, 8, m[2])
    hline(d, 22, 24, 8, m[0])
    hline(d, 25, 29, 8, m[1])
    px(d, 30, 8, m[0])

    hline(d, 16, 21, 9, m[0])
    hline(d, 25, 29, 9, m[0])

    # Pinched upper crown of Hat 3 (x=11..23, y=1..6)
    hline(d, 13, 19, 1, m[0])

    px(d, 12, 2, m[0])
    px(d, 13, 2, m[4])
    hline(d, 14, 15, 2, m[5])  # Bright top-left ridge above pinch
    hline(d, 16, 17, 2, m[4])
    hline(d, 18, 19, 2, m[3])
    hline(d, 20, 21, 2, m[0])

    px(d, 11, 3, m[0])
    hline(d, 12, 13, 3, m[4])  # Pinched front nose
    hline(d, 14, 18, 3, m[1])  # Indented top lengthwise pinch crease
    hline(d, 19, 20, 3, m[2])
    px(d, 21, 3, m[1])
    px(d, 22, 3, m[0])

    px(d, 11, 4, m[0])
    px(d, 12, 4, m[3])
    px(d, 13, 4, m[1])         # Side pinch dimple
    hline(d, 14, 17, 4, m[4])  # Lit lower crown ridge below top pinch
    hline(d, 18, 19, 4, m[3])
    hline(d, 20, 21, 4, m[2])
    px(d, 22, 4, m[1])
    px(d, 23, 4, m[0])

    # Crown base + curved brown leather hatband
    px(d, 11, 5, w[0])
    hline(d, 12, 13, 5, w[4])
    hline(d, 14, 16, 5, m[3])
    hline(d, 17, 19, 5, m[2])
    hline(d, 20, 22, 5, m[1])
    px(d, 23, 5, m[0])

    # --- ONE RUST-COLOURED FEATHER (tucked into hatband at x=18..19, sweeping to x=28, y=0..1) ---
    # Quill emerging from behind hatband
    px(d, 18, 5, cr[5])
    px(d, 19, 5, cr[3])
    px(d, 20, 5, r[0])

    # Sweeping diagonally up and right with lit upper vane and shaded lower vane
    px(d, 18, 4, r[0])
    px(d, 19, 4, r[3])
    px(d, 20, 4, r[2])
    px(d, 21, 4, r[1])
    px(d, 22, 4, r[0])

    px(d, 19, 3, r[0])
    px(d, 20, 3, r[4])
    px(d, 21, 3, r[3])
    px(d, 22, 3, r[2])
    px(d, 23, 3, r[1])
    hline(d, 24, 25, 3, r[0])

    hline(d, 20, 21, 2, r[0])
    hline(d, 22, 23, 2, r[4])
    px(d, 24, 2, r[3])
    px(d, 25, 2, r[2])
    px(d, 26, 2, r[1])
    px(d, 27, 2, r[0])

    hline(d, 22, 23, 1, r[0])
    hline(d, 24, 25, 1, r[4])
    hline(d, 26, 27, 1, r[3])
    px(d, 28, 1, r[0])

    hline(d, 24, 27, 0, r[0])

    # Curved hatband passing cleanly over the quill base at y=6
    hline(d, 12, 13, 6, w[0])
    hline(d, 14, 16, 6, w[4])
    hline(d, 17, 19, 6, w[3])
    hline(d, 20, 21, 6, w[2])
    px(d, 22, 6, w[1])
    px(d, 23, 6, w[0])

    return img


def draw_lodge_slat_back_carrier() -> Image.Image:
    """32x32 px: A tall U-shaped ash frame stands on two square toes, with split birch
    rounds strapped upright and their pale cut ends visible above the top bar."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    a = PAL["cedar"]      # 0..6 blond ash wood frame, slats & square toes
    c = PAL["cream"]      # 0..6 pale cut ends & split birch inner wood
    bk = PAL["concrete"]  # 0..6 birch bark ramp & dark lenticels
    wh = PAL["white"]     # 0..6 bright white birch bark highlight
    dw = PAL["darkwood"]  # 0..5 dark leather strap
    yl = PAL["yellow"]    # 0..5 brass strap buckle
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # --- 1. GROUND CONTACT SHADOW (opaque pixels only) ---
    hline(d, 4, 9, 30, ink[0])
    hline(d, 5, 9, 31, asp[1])
    hline(d, 22, 27, 30, ink[0])
    hline(d, 22, 26, 31, asp[1])
    hline(d, 10, 21, 29, asp[0])
    hline(d, 11, 20, 30, asp[1])

    # --- 2. HORIZONTAL BACK SLATS OF THE SLAT-BACK (x=5..26) ---
    # Top Bar (y=6..9) - pale cut birch ends will rise prominently above this at y=1..6
    hline(d, 5, 26, 6, a[0])
    hline(d, 5, 11, 7, a[6])
    hline(d, 12, 26, 7, a[5])
    hline(d, 5, 11, 8, a[4])
    hline(d, 12, 21, 8, a[3])
    hline(d, 22, 26, 8, a[2])
    hline(d, 5, 26, 9, a[0])

    # Slat 2 (y=11..14)
    hline(d, 5, 26, 11, a[0])
    hline(d, 5, 26, 12, a[5])
    hline(d, 5, 21, 13, a[3])
    hline(d, 22, 26, 13, a[2])
    hline(d, 5, 26, 14, a[0])

    # Slat 3 (y=19..22)
    hline(d, 5, 26, 19, a[0])
    hline(d, 5, 26, 20, a[5])
    hline(d, 5, 21, 21, a[3])
    hline(d, 22, 26, 21, a[2])
    hline(d, 5, 26, 22, a[0])

    # --- 3. TALL U-SHAPED OUTER ASH FRAME (x=3..28, y=5..28) ---
    # Left upright arm (x=3..6, y=5..24)
    hline(d, 4, 5, 5, a[0])
    px(d, 3, 6, a[0])
    hline(d, 4, 5, 6, a[6])  # 3/4 top end-grain of left post
    px(d, 6, 6, a[0])

    vline(d, 3, 7, 25, a[0])
    vline(d, 4, 7, 25, a[5])
    vline(d, 5, 7, 25, a[4])
    vline(d, 6, 7, 24, a[0])
    # Mortise joins where slats meet inner edge of left post
    for sy in (7, 8, 12, 13, 20, 21):
        px(d, 6, sy, a[2])

    # Right upright arm (x=25..28, y=5..24)
    hline(d, 26, 27, 5, a[0])
    px(d, 25, 6, a[0])
    hline(d, 26, 27, 6, a[5])  # 3/4 top end-grain of right post
    px(d, 28, 6, a[0])

    vline(d, 25, 7, 24, a[0])
    vline(d, 26, 7, 25, a[4])
    vline(d, 27, 7, 25, a[2])
    vline(d, 28, 7, 25, a[0])
    for sy in (7, 8, 12, 13, 20, 21):
        px(d, 25, sy, a[2])

    # Continuous curved U-shaped bottom cradle (y=24..28)
    px(d, 6, 24, a[3])
    px(d, 7, 24, a[0])
    px(d, 24, 24, a[0])
    px(d, 25, 24, a[3])

    hline(d, 6, 7, 25, a[5])
    hline(d, 8, 23, 25, a[0])
    hline(d, 24, 25, 25, a[4])

    px(d, 4, 26, a[0])
    hline(d, 5, 19, 26, a[5])   # Lit 3/4 top shelf of bottom U-bend
    hline(d, 20, 26, 26, a[4])
    px(d, 27, 26, a[0])

    px(d, 5, 27, a[0])
    hline(d, 6, 18, 27, a[3])   # Front face of bottom U-bend
    hline(d, 19, 25, 27, a[2])
    px(d, 26, 27, a[0])

    hline(d, 6, 25, 28, a[0])   # Rounded U bottom outline

    # --- 4. UPRIGHT SPLIT BIRCH ROUNDS (x=8..23, y=1..25) ---
    # Pale cut ends in strict 3/4 view rising clearly above the y=6..9 top bar!

    # Back-left split round (D-shaped pale cut top plane: x=9..15, y=1..5)
    hline(d, 10, 14, 1, c[0])
    px(d, 9, 2, c[0])
    hline(d, 10, 12, 2, c[6])
    hline(d, 13, 14, 2, c[5])
    px(d, 15, 2, c[0])

    px(d, 9, 3, c[0])
    hline(d, 10, 11, 3, c[6])
    hline(d, 12, 13, 3, c[4])  # Heartwood ring hint
    px(d, 14, 3, c[5])
    px(d, 15, 3, c[0])

    px(d, 9, 4, c[0])
    hline(d, 10, 14, 4, c[4])  # Straight split chord
    px(d, 15, 4, c[0])

    # Back-right split round (wedge pale cut top plane: x=16..22, y=2..5)
    hline(d, 17, 20, 2, c[0])
    px(d, 16, 3, c[0])
    hline(d, 17, 19, 3, c[5])
    px(d, 20, 3, c[4])
    px(d, 21, 3, c[0])

    px(d, 16, 4, c[0])
    hline(d, 17, 18, 4, c[6])
    hline(d, 19, 20, 4, c[4])
    px(d, 21, 4, c[3])
    px(d, 22, 4, c[0])

    # Front-left split birch round (x=8..12, y=4..25): pale cut end + white birch bark
    hline(d, 9, 11, 4, c[0])
    px(d, 8, 5, c[0])
    hline(d, 9, 10, 5, c[6])
    px(d, 11, 5, c[5])
    px(d, 12, 5, c[0])

    px(d, 8, 6, c[0])
    px(d, 9, 6, c[5])
    hline(d, 10, 11, 6, c[4])
    px(d, 12, 6, c[0])

    px(d, 8, 7, bk[0])
    hline(d, 9, 11, 7, c[1])   # Cut rim bevel
    px(d, 12, 7, bk[0])

    vline(d, 8, 8, 24, bk[0])
    vline(d, 9, 8, 24, wh[6])  # Bright papery white birch bark highlight
    vline(d, 10, 8, 24, bk[6])
    vline(d, 11, 8, 24, bk[4])
    vline(d, 12, 8, 24, bk[0])
    hline(d, 8, 12, 25, bk[0])

    # Front-left birch bark horizontal lenticels
    px(d, 9, 10, bk[1])
    px(d, 10, 10, bk[0])
    px(d, 10, 13, bk[1])
    px(d, 11, 13, bk[0])
    px(d, 9, 19, bk[0])
    px(d, 10, 19, bk[1])
    px(d, 10, 23, bk[0])
    px(d, 11, 23, bk[1])

    # Front-center split birch round (x=12..18, y=3..25): turned to show flat pale split inner wood!
    hline(d, 14, 16, 3, c[0])
    px(d, 13, 4, c[0])
    hline(d, 14, 15, 4, c[6])
    px(d, 16, 4, c[5])
    px(d, 17, 4, c[0])

    px(d, 12, 5, c[0])
    hline(d, 13, 15, 5, c[6])
    hline(d, 16, 17, 5, c[4])
    px(d, 18, 5, c[0])

    px(d, 12, 6, c[0])
    hline(d, 13, 16, 6, c[5])
    px(d, 17, 6, c[3])
    px(d, 18, 6, c[0])

    px(d, 12, 7, c[0])
    hline(d, 13, 17, 7, c[2])  # Front split edge bevel
    px(d, 18, 7, c[0])

    vline(d, 12, 8, 24, c[0])
    vline(d, 13, 8, 24, c[5])  # Lit split wood plane
    vline(d, 14, 8, 24, c[4])
    vline(d, 15, 8, 24, c[4])
    vline(d, 16, 8, 24, c[3])  # Shaded split wood bevel
    vline(d, 17, 8, 24, bk[5]) # Sliver of white bark on right side of wedge
    vline(d, 18, 8, 24, bk[0])
    hline(d, 12, 18, 25, c[0])

    # Vertical split wood grain streaks + bark ticks on edge
    vline(d, 15, 10, 13, c[3])
    vline(d, 14, 19, 22, c[3])
    px(d, 17, 11, bk[1])
    px(d, 17, 21, bk[1])

    # Front-right split birch round (x=18..23, y=4..25): pale cut end + curved white bark
    hline(d, 19, 21, 4, c[0])
    px(d, 18, 5, c[0])
    hline(d, 19, 20, 5, c[5])
    hline(d, 21, 22, 5, c[4])
    px(d, 23, 5, c[0])

    px(d, 18, 6, c[0])
    hline(d, 19, 21, 6, c[4])
    px(d, 22, 6, c[3])
    px(d, 23, 6, c[0])

    px(d, 18, 7, bk[0])
    hline(d, 19, 22, 7, c[1])
    px(d, 23, 7, bk[0])

    vline(d, 18, 8, 24, bk[0])
    vline(d, 19, 8, 24, bk[6])
    vline(d, 20, 8, 24, bk[5])
    vline(d, 21, 8, 24, bk[4])
    vline(d, 22, 8, 24, bk[2])
    vline(d, 23, 8, 24, bk[0])
    hline(d, 18, 23, 25, bk[0])

    # Front-right birch bark horizontal lenticels
    px(d, 19, 9, bk[1])
    px(d, 20, 9, bk[0])
    px(d, 20, 12, bk[0])
    px(d, 21, 12, bk[1])
    px(d, 19, 20, bk[0])
    px(d, 20, 20, bk[1])
    px(d, 21, 23, bk[0])
    px(d, 22, 23, bk[0])

    # --- 5. HORIZONTAL LEATHER STRAP & BRASS BUCKLE (x=3..28, y=14..17) ---
    # Wraps around ash side posts at y=14..16 and curves slightly down across logs at y=15..17
    hline(d, 3, 7, 14, dw[0])
    px(d, 3, 15, dw[0])
    hline(d, 4, 6, 15, dw[5])
    px(d, 7, 15, dw[4])
    hline(d, 3, 7, 16, dw[0])

    hline(d, 24, 28, 14, dw[0])
    hline(d, 24, 25, 15, dw[3])
    hline(d, 26, 27, 15, dw[2])
    px(d, 28, 15, dw[0])
    hline(d, 24, 28, 16, dw[0])

    hline(d, 8, 23, 15, dw[0])
    hline(d, 8, 13, 16, dw[5])
    hline(d, 18, 20, 16, dw[3])
    hline(d, 21, 23, 16, dw[2])
    hline(d, 8, 23, 17, dw[0])

    # Brass buckle centered on the strap (x=14..17, y=15..17)
    px(d, 14, 15, yl[4])
    px(d, 15, 15, yl[5])
    px(d, 16, 15, yl[3])
    px(d, 17, 15, yl[1])

    px(d, 14, 16, yl[3])
    px(d, 15, 16, dw[4])
    px(d, 16, 16, yl[4])
    px(d, 17, 16, yl[2])

    px(d, 14, 17, yl[1])
    hline(d, 15, 16, 17, yl[2])
    px(d, 17, 17, yl[0])

    # --- 6. TWO PROJECTING 3D SQUARE TOES (x=4..9 & x=22..27, y=25..30) ---
    # Left square toe: bright 3/4 square top plane (y=26..27) + square front face (y=28..29)
    hline(d, 4, 9, 25, a[0])
    px(d, 4, 26, a[0])
    hline(d, 5, 7, 26, a[6])
    px(d, 8, 26, a[5])
    px(d, 9, 26, a[0])

    px(d, 4, 27, a[0])
    hline(d, 5, 7, 27, a[5])
    px(d, 8, 27, a[6])
    px(d, 9, 27, a[0])

    px(d, 4, 28, a[0])
    hline(d, 5, 7, 28, a[4])
    px(d, 8, 28, a[3])
    px(d, 9, 28, a[0])

    px(d, 4, 29, a[0])
    hline(d, 5, 7, 29, a[3])
    px(d, 8, 29, a[2])
    px(d, 9, 29, a[0])

    hline(d, 4, 9, 30, a[0])

    # Right square toe: 3/4 square top plane (y=26..27) + square front face (y=28..29)
    hline(d, 22, 27, 25, a[0])
    px(d, 22, 26, a[0])
    hline(d, 23, 25, 26, a[5])
    px(d, 26, 26, a[4])
    px(d, 27, 26, a[0])

    px(d, 22, 27, a[0])
    hline(d, 23, 25, 27, a[5])
    px(d, 26, 27, a[4])
    px(d, 27, 27, a[0])

    px(d, 22, 28, a[0])
    hline(d, 23, 25, 28, a[3])
    px(d, 26, 28, a[2])
    px(d, 27, 28, a[0])

    px(d, 22, 29, a[0])
    hline(d, 23, 25, 29, a[2])
    px(d, 26, 29, a[1])
    px(d, 27, 29, a[0])

    hline(d, 22, 27, 30, a[0])

    return img


def draw_hunters_berry_jam_crock() -> Image.Image:
    """16x16 px: A squat plum-glazed crock has a bulging belly and a cream cloth cap
    cinched tightly into a flared ruffle at the neck."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    c = PAL["cream"]     # 0..6 cream cloth cap & flared ruffle
    w = PAL["wood"]      # 0..6 tight twine cinch at neck
    p = PAL["pink"]      # 0..5 plum ceramic glaze
    rt_dark = PAL["rooftile"][1]  # #562945 deep plum shadow glaze
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # --- 1. SOFT GROUND CONTACT SHADOW (y=14..15) ---
    px(d, 3, 14, asp[1])
    px(d, 12, 14, asp[1])
    px(d, 4, 15, asp[1])
    hline(d, 5, 10, 15, ink[0])
    px(d, 11, 15, asp[1])

    # --- 2. SQUAT PLUM-GLAZED CROCK WITH BULGING BELLY (x=1..14, y=8..14) ---
    # Upper belly shoulder (y=8..9) curving rapidly out into plump 14px squat belly (y=10..11)
    px(d, 2, 8, p[0])
    px(d, 12, 8, p[1])
    px(d, 13, 8, p[0])

    px(d, 2, 9, p[0])
    px(d, 3, 9, p[2])
    px(d, 4, 9, p[3])
    px(d, 5, 9, p[2])
    px(d, 7, 9, p[1])
    px(d, 8, 9, p[2])
    hline(d, 10, 11, 9, p[1])
    px(d, 12, 9, rt_dark)
    px(d, 13, 9, p[0])

    # Maximum bulging squat belly (y=10..11, x=1..14) with glossy top-left ceramic highlight
    px(d, 1, 10, p[0])
    px(d, 2, 10, p[2])
    px(d, 3, 10, p[4])
    px(d, 4, 10, p[5])  # Glossy ceramic glaze pinpoint glint
    px(d, 5, 10, p[4])
    px(d, 6, 10, p[3])
    hline(d, 7, 8, 10, p[2])
    hline(d, 9, 10, 10, p[1])
    px(d, 11, 10, rt_dark)
    px(d, 12, 10, p[1])  # Subtle right-side glaze reflection
    px(d, 13, 10, rt_dark)
    px(d, 14, 10, p[0])

    px(d, 1, 11, p[0])
    px(d, 2, 11, p[2])
    hline(d, 3, 4, 11, p[4])
    px(d, 5, 11, p[3])
    hline(d, 6, 7, 11, p[2])
    hline(d, 8, 9, 11, p[1])
    hline(d, 10, 11, 11, rt_dark)
    px(d, 12, 11, p[2])  # Glossy ceramic rim bounce
    px(d, 13, 11, rt_dark)
    px(d, 14, 11, p[0])

    # Lower belly curve tapering smoothly to base (y=12..14)
    px(d, 2, 12, p[0])
    px(d, 3, 12, p[2])
    px(d, 4, 12, p[3])
    hline(d, 5, 6, 12, p[2])
    hline(d, 7, 8, 12, p[1])
    hline(d, 9, 10, 12, rt_dark)
    px(d, 11, 12, p[1])
    px(d, 12, 12, rt_dark)
    px(d, 13, 12, p[0])

    px(d, 3, 13, p[0])
    hline(d, 4, 6, 13, p[1])
    hline(d, 7, 10, 13, rt_dark)
    hline(d, 11, 12, 13, p[0])

    hline(d, 4, 11, 14, p[0])

    # --- 3. CREAM CLOTH CAP TOP PLANE (3/4 top-down view: x=4..11, y=1..4) ---
    hline(d, 5, 10, 1, c[0])

    px(d, 4, 2, c[0])
    hline(d, 5, 6, 2, c[6])
    hline(d, 7, 8, 2, c[5])
    px(d, 9, 2, c[4])
    px(d, 10, 2, c[3])
    px(d, 11, 2, c[0])

    px(d, 4, 3, c[0])
    px(d, 5, 3, c[6])
    hline(d, 6, 7, 3, c[5])
    hline(d, 8, 9, 3, c[4])
    px(d, 10, 3, c[3])
    px(d, 11, 3, c[0])

    px(d, 4, 4, c[0])
    px(d, 5, 4, c[4])
    px(d, 6, 4, c[5])
    px(d, 7, 4, c[4])
    px(d, 8, 4, c[3])
    px(d, 9, 4, c[2])
    px(d, 10, 4, c[1])
    px(d, 11, 4, c[0])

    # --- 4. TIGHT TWINE CINCH AT NECK (pinched inward to x=5..10 at y=5) ---
    px(d, 5, 5, w[0])
    px(d, 6, 5, w[5])
    px(d, 7, 5, w[6])  # Twine knot highlight
    px(d, 8, 5, w[4])
    px(d, 9, 5, w[2])
    px(d, 10, 5, w[0])

    # --- 5. FLARED PLEATED CREAM RUFFLE (flaring out to x=3..12 at y=6..8) ---
    px(d, 3, 6, c[0])
    px(d, 4, 6, c[6])
    px(d, 5, 6, c[4])
    px(d, 6, 6, c[5])
    px(d, 7, 6, c[2])
    px(d, 8, 6, c[5])
    px(d, 9, 6, c[3])
    px(d, 10, 6, c[2])
    px(d, 11, 6, c[3])
    px(d, 12, 6, c[0])

    px(d, 3, 7, c[0])
    px(d, 4, 7, c[5])
    px(d, 5, 7, c[2])
    px(d, 6, 7, c[6])  # Raised lit pleat
    px(d, 7, 7, c[4])
    px(d, 8, 7, c[1])  # Deep center pleat valley
    px(d, 9, 7, c[5])  # Raised front-right pleat
    px(d, 10, 7, c[2])
    px(d, 11, 7, c[3])
    px(d, 12, 7, c[0])

    # Wavy scalloped bottom hem of the flared ruffle draping over the plum shoulder
    hline(d, 3, 4, 8, c[0])
    px(d, 5, 8, p[0])
    px(d, 6, 8, c[4])  # Hanging front-left ruffle scallop
    px(d, 7, 8, c[0])
    px(d, 8, 8, p[0])
    px(d, 9, 8, c[3])  # Hanging front-right ruffle scallop
    hline(d, 10, 11, 8, c[0])

    # Seal hanging scallops in their own darkest cream ramp outline
    px(d, 6, 9, c[0])
    px(d, 9, 9, c[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hunters-felt-hat-nest", (32, 16), draw_hunters_felt_hat_nest()),
        ("fa-lodge-slat-back-carrier", (32, 32), draw_lodge_slat_back_carrier()),
        ("fa-hunters-berry-jam-crock", (16, 16), draw_hunters_berry_jam_crock()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()