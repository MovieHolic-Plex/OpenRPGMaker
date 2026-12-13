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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {w}x{h}")
    img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def row_pixels(img: Image.Image, x_start: int, y: int, colors: list[tuple[int, int, int, int]]) -> None:
    for i, c in enumerate(colors):
        px(img, x_start + i, y, c)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def draw_ink_carrier() -> Image.Image:
    """fa-library-ink-carrier: 32x32 px."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    w = PAL["wood"]
    cd = PAL["cedar"]
    ku = PAL["kuro"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Soft opaque contact shadow under the carrier
    hline(img, 3, 28, 29, asp[1])
    hline(img, 4, 27, 29, ink[0])
    hline(img, 6, 25, 30, asp[1])

    # Back rim and interior dark recess of the 3/4 oak carrier tray
    hline(img, 5, 26, 12, w[0])
    hline(img, 5, 15, 13, w[5])
    hline(img, 16, 26, 13, w[4])
    rect(img, 6, 14, 25, 23, w[1])

    # Center oak divider top edge between the two compartments
    vline(img, 15, 13, 17, w[5])
    vline(img, 16, 13, 17, w[3])

    # Helper to draw each broad square black-glass ink bottle (8px wide)
    def draw_square_bottle(bx: int) -> None:
        # Cork stopper
        hline(img, bx + 2, bx + 5, 9, cd[0])
        row_pixels(img, bx + 2, 10, [cd[0], cd[6], cd[4], cd[0]])
        # Broad square glass neck flange and throat
        row_pixels(img, bx + 1, 11, [ku[0], ku[6], ku[4], ku[3], ku[2], ku[0]])
        row_pixels(img, bx + 2, 12, [ku[0], ku[4], ku[2], ku[0]])
        # Broad square 3/4 top shoulder plane
        row_pixels(img, bx, 13, [ku[0], ku[4], ku[5], ku[4], ku[3], ku[3], ku[2], ku[0]])
        row_pixels(img, bx, 14, [ku[0], ku[5], ku[7], ku[5], ku[4], ku[3], ku[2], ku[0]])
        row_pixels(img, bx, 15, [ku[0], ku[5], ku[6], ku[4], ku[3], ku[2], ku[1], ku[0]])
        # Front horizontal bevel ridge of the square glass shoulder
        row_pixels(img, bx, 16, [ku[0], ku[6], ku[7], ku[6], ku[5], ku[4], ku[2], ku[0]])
        # Glossy black-glass vertical front body
        for by in range(17, 24):
            sheen = ku[6] if by == 18 else (ku[5] if by < 21 else ku[3])
            row_pixels(img, bx, by, [ku[0], sheen, ku[2], ku[1], ink[0], ink[0], ku[1], ku[0]])

    draw_square_bottle(7)
    draw_square_bottle(17)

    # Tall cutout handle arching over both bottles (y=1..8) + side uprights (y=4..18)
    hline(img, 6, 25, 1, w[0])
    px(img, 5, 2, w[0])
    px(img, 26, 2, w[0])
    hline(img, 6, 18, 2, w[6])
    hline(img, 19, 25, 2, w[5])
    px(img, 4, 3, w[0])
    px(img, 27, 3, w[0])
    hline(img, 5, 16, 3, w[6])
    hline(img, 17, 26, 3, w[5])

    # Handle front beam (y=4..8)
    rect(img, 4, 4, 27, 8, w[4])
    rect(img, 19, 4, 26, 8, w[3])
    vline(img, 3, 4, 17, w[0])
    vline(img, 28, 4, 17, w[0])
    hline(img, 7, 24, 8, w[0])
    # Subtle oak grain on handle beam
    hline(img, 6, 10, 5, w[5])
    hline(img, 21, 25, 6, w[2])

    # Tall cutout hand-grip hole in handle (transparent interior + 3/4 inner bottom thickness)
    hline(img, 11, 20, 4, w[0])
    for cy in (5, 6):
        px(img, 11, cy, w[0])
        px(img, 20, cy, w[0])
        for cx in range(12, 20):
            px(img, cx, cy, TRANSPARENT)
    px(img, 11, 7, w[0])
    px(img, 20, 7, w[0])
    hline(img, 12, 17, 7, w[5])
    hline(img, 18, 19, 7, w[4])

    # Handle side uprights connecting down to the low carrier tray (y=8..17)
    for uy in range(8, 17):
        row_pixels(img, 4, uy, [w[5], w[4], w[0]])
        row_pixels(img, 25, uy, [w[0], w[4], w[3]])

    # Low oak carrier front wall (y=16..28), WITH a front U-notch at x=8..13, y=16..22
    # revealing the left bottle's black glass shoulder!
    # Left front post (x=3..7, y=16..22)
    for fy in range(16, 23):
        px(img, 3, fy, w[0])
        px(img, 4, fy, w[5] if fy < 19 else w[4])
        px(img, 5, fy, w[4])
        px(img, 6, fy, w[4] if fy != 18 else w[2])
        px(img, 7, fy, w[0])  # Left inner outline of front notch
    px(img, 4, 16, w[6])
    px(img, 5, 16, w[6])
    px(img, 6, 16, w[5])

    # Un-notched right front oak wall (x=14..28, y=16..22) covering right bottle front
    px(img, 14, 16, w[0])
    hline(img, 15, 21, 16, w[6])
    hline(img, 22, 27, 16, w[5])
    px(img, 28, 16, w[0])
    for fy in range(17, 23):
        px(img, 14, fy, w[0])  # Right inner outline of front notch
        px(img, 15, fy, w[5])  # Top-left light catching right inner bevel of notch
        for fx in range(16, 28):
            shade = w[4] if fx < 23 else w[3]
            px(img, fx, fy, shade)
        px(img, 28, fy, w[0])

    # Notch bottom sill at y=22..23 (x=8..13)
    hline(img, 8, 13, 22, w[0])
    hline(img, 8, 12, 23, w[6])
    px(img, 13, 23, w[5])

    # Lower continuous oak carrier body & base molding (y=23..28)
    for fy in range(23, 26):
        px(img, 3, fy, w[0])
        for fx in range(4, 28):
            if fy == 23 and 8 <= fx <= 13:
                continue
            px(img, fx, fy, w[4] if fx < 22 else w[3])
        px(img, 28, fy, w[0])

    # Wood grain & joinery dowel accents on oak front
    hline(img, 17, 23, 19, w[5])
    hline(img, 19, 25, 21, w[2])
    hline(img, 6, 15, 25, w[3])
    hline(img, 18, 25, 24, w[2])
    px(img, 5, 19, w[1])
    px(img, 26, 19, w[1])

    # Protruding bottom oak plinth (y=26..28)
    px(img, 3, 26, w[0])
    hline(img, 4, 19, 26, w[5])
    hline(img, 20, 27, 26, w[4])
    px(img, 28, 26, w[0])

    px(img, 3, 27, w[0])
    hline(img, 4, 18, 27, w[3])
    hline(img, 19, 27, 27, w[2])
    px(img, 28, 27, w[0])

    hline(img, 4, 27, 28, w[0])

    return img


def draw_split_book_display() -> Image.Image:
    """fa-library-split-book-display: 32x32 px."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ib = PAL["ibushi"]
    wh = PAL["white"]
    cr = PAL["cream"]
    wd = PAL["wood"]
    br = PAL["brick"]
    yl = PAL["yellow"]
    fl = PAL["foliage"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Soft opaque contact shadow under the standing birch round
    hline(img, 8, 23, 30, asp[1])
    hline(img, 5, 26, 29, asp[1])
    hline(img, 6, 25, 29, ink[0])

    # Helper for cylindrical white birch bark color across x=5..26
    def bark_shade(x: int) -> tuple[int, int, int, int]:
        if x <= 7:
            return ib[6]
        if x <= 13:
            return wh[6]
        if x <= 17:
            return wh[5]
        if x <= 20:
            return ib[7]
        if x <= 22:
            return ib[6]
        if x <= 24:
            return ib[4]
        return ib[3]

    # 1. Thick standing birch round lower base (x=5..26, curved cut base y=26..28)
    for x in range(5, 27):
        if x in (5, 26):
            yb = 26
        elif x in (6, 7, 24, 25):
            yb = 27
        else:
            yb = 28
        for y in range(19, yb):
            if x in (5, 26):
                px(img, x, y, ib[0])
            else:
                px(img, x, y, bark_shade(x))
        px(img, x, yb, ib[0])

    # 2. Tall Left Jaw of the split birch round (x=2..14, rising to y=10..12)
    # Outer white birch bark flaring left
    for y in range(12, 23):
        x_left = 2 if y <= 17 else (3 if y <= 19 else 4)
        px(img, x_left, y, ib[0])
        for x in range(x_left + 1, 8):
            px(img, x, y, wh[6] if x >= x_left + 2 else ib[6])
    # 3/4 flat saw-cut top plane of tall left jaw (y=10..12, x=2..8)
    hline(img, 3, 7, 10, ib[0])
    row_pixels(img, 2, 11, [ib[0], cr[6], cr[5], cr[4], cr[5], cr[0]])
    row_pixels(img, 2, 12, [ib[0], cr[5], cr[4], cr[5], cr[0]])
    # Inner split golden-cream wood cheek of left jaw sloping into central cleft
    for y in range(13, 24):
        for x in range(6, 15):
            px(img, x, y, cr[4] if (x + y) % 3 != 0 else cr[3])
    # Left jaw birch bark horizontal lenticel dashes
    hline(img, 3, 5, 15, ib[1])
    px(img, 4, 16, ib[5])
    hline(img, 4, 6, 19, ib[0])

    # 3. Central V-split cleft running down into the birch trunk (x=12..17, y=18..26)
    for y in range(18, 25):
        px(img, 12, y, cr[4])
        px(img, 13, y, cr[3])
        px(img, 14, y, wd[0])  # Deep vertical split crack
        px(img, 15, y, cr[2])
        px(img, 16, y, cr[3])
    px(img, 13, 25, ib[2])
    px(img, 14, 25, ib[0])
    px(img, 15, 25, cr[2])
    px(img, 14, 26, ib[0])

    # Birch bark dark lenticels on the lower round base
    hline(img, 7, 10, 22, ib[1])
    px(img, 8, 23, ib[5])
    hline(img, 9, 12, 25, ib[0])
    px(img, 10, 26, ib[5])
    hline(img, 6, 8, 26, ib[2])
    hline(img, 17, 20, 24, ib[1])
    px(img, 18, 25, ib[4])
    hline(img, 21, 24, 26, ib[0])

    # 4. Large Open Picture Book (x=5..27, y=2..18) cradled inside the uneven jaws
    # Hardbound burgundy cover rim
    rect(img, 5, 4, 27, 17, br[2])
    vline(img, 5, 4, 17, br[0])
    vline(img, 27, 4, 17, br[0])
    hline(img, 6, 26, 18, br[0])
    hline(img, 6, 15, 17, br[3])
    px(img, 16, 18, br[0])

    # Gull-wing top outline of open pages
    hline(img, 8, 14, 2, cr[0])
    hline(img, 6, 7, 3, cr[0])
    px(img, 15, 3, cr[0])
    px(img, 16, 4, cr[0])
    px(img, 17, 3, cr[0])
    hline(img, 18, 24, 2, cr[0])
    hline(img, 25, 26, 3, cr[0])

    # Left and Right open page faces + 3/4 bottom page-block thickness
    for x in range(6, 16):
        top_y = 3 if (8 <= x <= 14) else 4
        bot_y = 14 if (8 <= x <= 14) else 15
        paper = wh[6] if x <= 13 else (cr[6] if x == 14 else cr[4])
        for y in range(top_y, bot_y + 1):
            px(img, x, y, paper)
        # Page thickness below left page
        px(img, x, bot_y + 1, cr[0] if x == 6 else cr[4])
        if bot_y + 2 <= 16:
            px(img, x, bot_y + 2, cr[3])

    # Center spine gutter (x=16)
    vline(img, 16, 5, 15, cr[2])
    px(img, 16, 16, cr[1])
    px(img, 16, 17, br[1])

    for x in range(17, 27):
        top_y = 3 if (18 <= x <= 24) else 4
        bot_y = 14 if (18 <= x <= 24) else 15
        paper = cr[5] if x == 17 else (wh[6] if x <= 25 else cr[6])
        for y in range(top_y, bot_y + 1):
            px(img, x, y, paper)
        px(img, x, bot_y + 1, cr[3])
        if bot_y + 2 <= 16:
            px(img, x, bot_y + 2, cr[2])

    # Left page storybook drop-cap & text lines
    px(img, 8, 5, br[4])
    px(img, 9, 5, yl[4])
    px(img, 8, 6, yl[3])
    px(img, 9, 6, br[3])
    hline(img, 11, 13, 6, cr[2])
    hline(img, 8, 13, 8, cr[2])
    hline(img, 8, 14, 10, cr[2])
    hline(img, 8, 12, 12, cr[2])

    # Right page illustration: ONE single lush green tree (x=18..25, y=4..13)
    row_pixels(img, 19, 13, [fl[5], fl[4], wd[3], wd[2], fl[3], fl[4]])
    row_pixels(img, 21, 11, [wd[3], wd[2]])
    row_pixels(img, 21, 12, [wd[4], wd[2]])
    row_pixels(img, 20, 4, [fl[5], fl[6], fl[5], fl[4]])
    row_pixels(img, 19, 5, [fl[5], fl[6], fl[6], fl[5], fl[4], fl[3]])
    row_pixels(img, 18, 6, [fl[4], fl[5], fl[6], fl[5], fl[4], fl[4], fl[3], fl[2]])
    row_pixels(img, 18, 7, [fl[4], fl[5], fl[5], fl[4], fl[3], fl[4], fl[2], fl[1]])
    row_pixels(img, 18, 8, [fl[3], fl[4], fl[4], fl[3], fl[2], fl[3], fl[2], fl[1]])
    row_pixels(img, 18, 9, [fl[2], fl[3], fl[3], fl[2], fl[1], fl[2], fl[1], fl[1]])
    row_pixels(img, 19, 10, [fl[2], fl[3], fl[2], fl[1], fl[2], fl[1]])

    # 5. Shorter Front-Right Jaw of the split birch round (y=16..26, x=16..29)
    # Clamping visibly over the bottom-right rim of the book without touching the tree
    hline(img, 18, 28, 16, cr[0])
    row_pixels(img, 17, 17, [cr[0], cr[5], cr[5], cr[5], cr[4], cr[5], cr[4], cr[4], cr[4], cr[3], cr[4], ib[0]])
    row_pixels(img, 16, 18, [cr[0], cr[4], cr[5], cr[4], cr[4], cr[3], cr[4], cr[3], cr[4], ib[7], ib[5], ib[4], ib[0]])

    # Outer white birch bark of the right jaw curving smoothly into the base cylinder
    for y in range(19, 26):
        x_right = 29 if y <= 21 else (28 if y <= 23 else 27)
        x_start = 17 if y <= 21 else 16
        for x in range(x_start, x_right):
            if x <= 17 and y <= 22:
                px(img, x, y, cr[3] if x == 17 else cr[2])
            elif x >= 26:
                px(img, x, y, ib[3] if x == x_right - 1 else ib[4])
            else:
                px(img, x, y, bark_shade(x))
        px(img, x_right, y, ib[0])

    # Birch bark dark lenticels on the front-right jaw
    hline(img, 19, 22, 20, ib[1])
    px(img, 20, 21, ib[5])
    hline(img, 24, 27, 21, ib[0])
    hline(img, 22, 25, 23, ib[2])

    return img


def draw_ribbon_tail_chaise() -> Image.Image:
    """fa-library-ribbon-tail-chaise: 48x32 px."""
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    cr = PAL["cream"]
    rd = PAL["red"]
    wd = PAL["wood"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadows under low chaise feet, chassis, and floor ribbon
    hline(img, 4, 34, 29, asp[1])
    hline(img, 5, 9, 29, ink[0])
    hline(img, 29, 33, 29, ink[0])
    hline(img, 10, 28, 28, ink[0])

    # Floor ribbon underside contact shadow (never entering the fork V-cut)
    px(img, 36, 27, ink[0])
    hline(img, 37, 38, 28, ink[0])
    hline(img, 39, 42, 29, ink[0])
    hline(img, 43, 45, 30, ink[0])
    px(img, 46, 30, asp[1])

    # 2. Low sculpted cream half-backrest along rear-left (x=8..23, y=5..8)
    hline(img, 9, 19, 5, cr[0])
    px(img, 8, 6, cr[0])
    hline(img, 9, 18, 6, cr[6])
    hline(img, 19, 20, 6, cr[5])
    px(img, 21, 6, cr[0])

    px(img, 8, 7, cr[0])
    hline(img, 9, 19, 7, cr[5])
    hline(img, 20, 21, 7, cr[4])
    px(img, 22, 7, cr[0])

    hline(img, 9, 21, 8, cr[4])
    hline(img, 22, 23, 8, cr[0])

    # 3. Low oak base rail & stubby bun feet (x=4..34, y=25..28)
    px(img, 4, 25, wd[0])
    hline(img, 5, 22, 25, wd[4])
    hline(img, 23, 33, 25, wd[3])
    px(img, 34, 25, wd[0])
    hline(img, 10, 28, 26, wd[0])

    # Left bun foot
    for fy in (26, 27):
        row_pixels(img, 5, fy, [wd[0], wd[5], wd[4], wd[2], wd[0]])
    hline(img, 6, 8, 28, wd[0])

    # Right bun foot
    for fy in (26, 27):
        row_pixels(img, 29, fy, [wd[0], wd[4], wd[3], wd[1], wd[0]])
    hline(img, 30, 32, 28, wd[0])

    # 4. Low cream reading couch cushion: 3/4 top plane (y=8..17) & front face (y=18..24)
    hline(img, 24, 33, 8, cr[0])
    px(img, 34, 9, cr[0])
    vline(img, 35, 10, 23, cr[0])
    vline(img, 3, 19, 23, cr[0])

    # Top cushion plane (y=9..17, x=10..34)
    for y in range(9, 18):
        for x in range(10, 35):
            if y == 9 and x == 34:
                continue
            if x == 11:
                col = cr[2]  # Cast shadow from thick red head roll
            elif x == 12:
                col = cr[3] if y > 11 else cr[4]
            elif y in (9, 10) and x <= 29:
                col = cr[6]
            elif y == 16 and 13 <= x <= 29:
                col = cr[6]  # Rounded front cushion roll highlight
            elif y == 17 or x >= 32:
                col = cr[4]
            else:
                col = cr[5]
            px(img, x, y, col)

    # Quilted button-tuft dimples on the 3/4 cream top cushion
    for tx in (16, 22, 28):
        px(img, tx, 13, cr[2])
        px(img, tx - 1, 13, cr[3])
        px(img, tx + 1, 13, cr[3])
        px(img, tx, 12, cr[6])
        px(img, tx - 1, 12, cr[6])

    # Cream upholstered front face & tailored welt seams (y=18..24, x=4..34)
    for x in range(4, 35):
        px(img, x, 18, cr[3] if x <= 30 else cr[2])
        for y in range(19, 22):
            if x in (16, 22, 28) and y <= 20:
                px(img, x, y, cr[2])
            elif x <= 21:
                px(img, x, y, cr[4])
            elif x <= 31:
                px(img, x, y, cr[3])
            else:
                px(img, x, y, cr[2])
        px(img, x, 22, cr[2] if x <= 20 else cr[1])
        px(img, x, 23, cr[3] if x <= 18 else (cr[2] if x <= 30 else cr[1]))
        px(img, x, 24, cr[0])

    # 5. Thick Red Upholstered Head Roll (x=2..11, y=6..21)
    # 3/4 cylindrical barrel receding from front (y=13) to back (y=6)
    hline(img, 4, 9, 6, rd[0])
    row_pixels(img, 3, 7, [rd[0], rd[4], rd[5], rd[5], rd[4], rd[3], rd[2], rd[0]])
    for y in range(8, 14):
        if y == 10:
            row_pixels(img, 2, y, [rd[0], rd[3], rd[4], rd[4], rd[3], rd[3], rd[2], rd[2], rd[1], rd[0]])
        else:
            row_pixels(img, 2, y, [rd[0], rd[3], rd[5], rd[5], rd[4], rd[4], rd[3], rd[2], rd[1], rd[0]])

    # Circular button-tufted front end cap of the thick red head roll (y=13..21)
    row_pixels(img, 4, 13, [rd[3], rd[5], rd[5], rd[4], rd[3], rd[1]])
    row_pixels(img, 3, 14, [rd[2], rd[4], rd[3], rd[2], rd[2], rd[2], rd[1], rd[1]])
    row_pixels(img, 2, 15, [rd[0], rd[3], rd[4], rd[4], rd[3], rd[3], rd[2], rd[2], rd[1], rd[0]])
    row_pixels(img, 2, 16, [rd[0], rd[4], rd[4], rd[5], rd[3], rd[2], rd[3], rd[2], rd[1], rd[0]])
    row_pixels(img, 2, 17, [rd[0], rd[3], rd[3], rd[2], rd[0], rd[1], rd[2], rd[2], rd[1], rd[0]])
    row_pixels(img, 2, 18, [rd[0], rd[3], rd[2], rd[3], rd[2], rd[2], rd[1], rd[2], rd[1], rd[0]])
    row_pixels(img, 2, 19, [rd[0], rd[2], rd[3], rd[2], rd[2], rd[2], rd[2], rd[1], rd[1], rd[0]])
    row_pixels(img, 3, 20, [rd[0], rd[2], rd[2], rd[2], rd[1], rd[1], rd[1], rd[0]])
    hline(img, 4, 9, 21, rd[0])
    # Bolster shadow onto cream front apron
    hline(img, 4, 9, 22, cr[1])

    # 6. Broad Fork-Ended Red Ribbon trailing from the foot onto the floor (x=30..46, y=11..29)
    # Cushion seam shadow where the broad ribbon is anchored at the foot
    vline(img, 29, 12, 16, cr[2])
    hline(img, 30, 33, 18, cr[2])

    # Top segment draping over the foot of the cream seat (x=30..34, y=11..17)
    hline(img, 30, 34, 11, rd[0])
    for x in range(30, 35):
        bright = x >= 33
        px(img, x, 12, rd[5] if bright else rd[4])
        px(img, x, 13, rd[4] if bright else rd[3])
        px(img, x, 14, rd[4] if bright else rd[3])
        px(img, x, 15, rd[4] if x == 34 else rd[3])
        px(img, x, 16, rd[3] if x == 34 else rd[2])
    hline(img, 30, 33, 17, rd[0])

    # Vertical/curved cascade down the foot face of the couch onto the floor (x=34..40)
    vline(img, 34, 17, 22, rd[0])

    # x=35
    px(img, 35, 12, rd[0])
    vline(img, 35, 13, 15, rd[4])
    vline(img, 35, 16, 20, rd[2])
    vline(img, 35, 21, 22, rd[1])
    px(img, 35, 23, rd[0])

    # x=36
    px(img, 36, 14, rd[0])
    vline(img, 36, 15, 18, rd[3])
    vline(img, 36, 19, 23, rd[2])
    vline(img, 36, 24, 25, rd[1])
    px(img, 36, 26, rd[0])

    # x=37
    px(img, 37, 17, rd[0])
    vline(img, 37, 18, 20, rd[3])
    vline(img, 37, 21, 24, rd[2])
    vline(img, 37, 25, 26, rd[3])
    px(img, 37, 27, rd[0])

    # x=38 (pooling flat onto the floor)
    px(img, 38, 19, rd[0])
    vline(img, 38, 20, 22, rd[4])
    vline(img, 38, 23, 25, rd[3])
    px(img, 38, 26, rd[2])
    px(img, 38, 27, rd[0])

    # x=39 (broad 9px floor trail with silky ripple sheen)
    px(img, 39, 20, rd[0])
    vline(img, 39, 21, 23, rd[5])
    vline(img, 39, 24, 26, rd[4])
    px(img, 39, 27, rd[3])
    px(img, 39, 28, rd[0])

    # x=40
    px(img, 40, 20, rd[0])
    vline(img, 40, 21, 23, rd[4])
    vline(img, 40, 24, 26, rd[3])
    px(img, 40, 27, rd[2])
    px(img, 40, 28, rd[0])

    # Fork-ended swallowtail V-cut lying flat on the floor (x=41..46)
    # x=41: V-notch apex at y=24
    px(img, 41, 20, rd[0])
    vline(img, 41, 21, 23, rd[4])
    px(img, 41, 24, rd[0])
    vline(img, 41, 25, 27, rd[3])
    px(img, 41, 28, rd[0])

    # x=42: upper prong y=20..23, transparent gap y=24, lower prong y=25..28
    row_pixels(img, 42, 20, [rd[0]])
    vline(img, 42, 21, 22, rd[4])
    px(img, 42, 23, rd[0])
    px(img, 42, 25, rd[0])
    vline(img, 42, 26, 27, rd[3])
    px(img, 42, 28, rd[0])

    # x=43: upper prong y=20..23, transparent gap y=24..25, lower prong y=26..29
    px(img, 43, 20, rd[0])
    vline(img, 43, 21, 22, rd[4])
    px(img, 43, 23, rd[0])
    px(img, 43, 26, rd[0])
    vline(img, 43, 27, 28, rd[3])
    px(img, 43, 29, rd[0])

    # x=44: upper prong y=20..22, transparent gap y=23..25, lower prong y=26..29
    px(img, 44, 20, rd[0])
    px(img, 44, 21, rd[3])
    px(img, 44, 22, rd[0])
    px(img, 44, 26, rd[0])
    vline(img, 44, 27, 28, rd[2])
    px(img, 44, 29, rd[0])

    # x=45: upper prong sharp tip y=20..21, lower prong tapering y=27..29
    px(img, 45, 20, rd[0])
    px(img, 45, 21, rd[0])
    px(img, 45, 27, rd[0])
    px(img, 45, 28, rd[2])
    px(img, 45, 29, rd[0])

    # x=46: lower prong sharp tip y=28..29
    px(img, 46, 28, rd[0])
    px(img, 46, 29, rd[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-ink-carrier", (32, 32), draw_ink_carrier()),
        ("fa-library-split-book-display", (32, 32), draw_split_book_display()),
        ("fa-library-ribbon-tail-chaise", (48, 32), draw_ribbon_tail_chaise()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()