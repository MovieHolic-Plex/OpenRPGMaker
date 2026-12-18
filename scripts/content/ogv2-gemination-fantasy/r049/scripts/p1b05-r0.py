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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, color)


def validate_image(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in palette")


def draw_acorn_nut(img: Image.Image, x0: int, y0: int) -> None:
    """Draws the glossy 8px-wide acorn nut body anchored below cap at y0 (nut spans y0+4..y0+8)."""
    # Glossy golden-chestnut billiard-ball acorn body (6px wide core inside 8px slot)
    ny = y0 + 4
    # Outline / shadow rim of nut
    for dy, (lx, rx) in enumerate([(1, 6), (1, 6), (1, 6), (1, 6), (2, 5)]):
        hline(img, x0 + lx, x0 + rx, ny + dy, col("floorwood", 0))

    # Rich glossy nut volume
    # Row 0 (just under cap shadow + bright specular)
    px(img, x0 + 2, ny + 0, col("floorwood", 4))
    px(img, x0 + 3, ny + 0, col("cream", 6))  # bright gloss spot
    px(img, x0 + 4, ny + 0, col("floorwood", 5))
    px(img, x0 + 5, ny + 0, col("floorwood", 2))

    # Row 1 (peak billiard shine)
    px(img, x0 + 2, ny + 1, col("cream", 6))
    px(img, x0 + 3, ny + 1, col("floorwood", 5))
    px(img, x0 + 4, ny + 1, col("floorwood", 4))
    px(img, x0 + 5, ny + 1, col("floorwood", 2))

    # Row 2 (warm amber mid-body)
    px(img, x0 + 2, ny + 2, col("floorwood", 4))
    px(img, x0 + 3, ny + 2, col("floorwood", 4))
    px(img, x0 + 4, ny + 2, col("floorwood", 3))
    px(img, x0 + 5, ny + 2, col("floorwood", 1))

    # Row 3 (lower rounded belly)
    px(img, x0 + 2, ny + 3, col("floorwood", 3))
    px(img, x0 + 3, ny + 3, col("floorwood", 3))
    px(img, x0 + 4, ny + 3, col("floorwood", 2))
    px(img, x0 + 5, ny + 3, col("floorwood", 1))


def draw_acorn_cap(img: Image.Image, x0: int, y0: int) -> None:
    """Draws the 8px-wide rounded textured brown acorn cap (y0..y0+3) + stem at y0-1."""
    # Stem nub
    px(img, x0 + 3, y0 - 1, col("wood", 4))
    px(img, x0 + 4, y0 - 1, col("darkwood", 1))

    # Cap silhouette (rounded dome: widths 4, 6, 8, 8)
    hline(img, x0 + 2, x0 + 5, y0 + 0, col("wood", 0))
    hline(img, x0 + 1, x0 + 6, y0 + 1, col("wood", 0))
    hline(img, x0 + 0, x0 + 7, y0 + 2, col("wood", 0))
    hline(img, x0 + 0, x0 + 7, y0 + 3, col("darkwood", 0))

    # Row 0 dome top highlight
    px(img, x0 + 2, y0 + 0, col("wood", 5))
    px(img, x0 + 3, y0 + 0, col("wood", 6))
    px(img, x0 + 4, y0 + 0, col("wood", 4))

    # Row 1 knobbly scale pattern
    px(img, x0 + 2, y0 + 1, col("wood", 6))
    px(img, x0 + 3, y0 + 1, col("wood", 3))
    px(img, x0 + 4, y0 + 1, col("wood", 5))
    px(img, x0 + 5, y0 + 1, col("wood", 2))

    # Row 2 textured dome widest band
    px(img, x0 + 1, y0 + 2, col("wood", 5))
    px(img, x0 + 2, y0 + 2, col("wood", 3))
    px(img, x0 + 3, y0 + 2, col("wood", 5))
    px(img, x0 + 4, y0 + 2, col("wood", 2))
    px(img, x0 + 5, y0 + 2, col("wood", 4))
    px(img, x0 + 6, y0 + 2, col("wood", 1))

    # Row 3 lower brim of cap overhanging the glossy nut
    px(img, x0 + 1, y0 + 3, col("wood", 3))
    px(img, x0 + 2, y0 + 3, col("wood", 4))
    px(img, x0 + 3, y0 + 3, col("wood", 2))
    px(img, x0 + 4, y0 + 3, col("wood", 3))
    px(img, x0 + 5, y0 + 3, col("wood", 1))
    px(img, x0 + 6, y0 + 3, col("darkwood", 1))


def build_acorn_billiard_rack() -> Image.Image:
    """32x32 px: Six glossy acorns fill a triangular bent-twig rack lying flat,
    with their rounded brown caps protruding above the low green rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the flat triangular rack
    draw.polygon([(14, 8), (1, 25), (3, 29), (28, 29), (30, 25), (17, 8)], fill=col("asphalt", 0))
    hline(img, 4, 27, 29, col("asphalt", 0))
    hline(img, 6, 25, 30, col("pavement", 0))

    # 2. Dark interior cavity of the rack so no transparent gaps appear between acorns
    draw.polygon([(15, 6), (2, 23), (29, 23), (16, 6)], fill=col("darkwood", 0))

    # 3. Back apex of bent-twig green rack (behind back acorn)
    hline(img, 13, 18, 5, col("foliage", 0))
    hline(img, 12, 19, 6, col("foliage", 4))
    px(img, 12, 6, col("foliage", 0))
    px(img, 19, 6, col("foliage", 0))
    hline(img, 11, 20, 7, col("foliage", 3))

    # 4. Row 1 (Back) Acorn: x=12..19, cap y=3..6, nut y=7..11
    draw_acorn_nut(img, 12, 3)

    # Upper sloped green bent-twig rails flanking Row 1
    for step in range(4):
        y = 7 + step
        lx = 11 - (step + 1) // 2
        rx = 20 + (step + 1) // 2
        # Left outer twig slope + 3px vertical bark wall
        px(img, lx - 1, y, col("foliage", 0))
        px(img, lx, y, col("foliage", 5))
        px(img, lx + 1, y, col("foliage", 3))
        vline(img, lx - 1, y + 1, y + 3, col("foliage", 2))
        px(img, lx - 1, y + 4, col("foliage", 0))
        # Right outer twig slope + shaded bark wall
        px(img, rx - 1, y, col("foliage", 3))
        px(img, rx, y, col("foliage", 4))
        px(img, rx + 1, y, col("foliage", 0))
        vline(img, rx + 1, y + 1, y + 3, col("foliage", 1))
        px(img, rx + 1, y + 4, col("foliage", 0))

    # Back acorn cap protrudes cleanly above apex green rim
    draw_acorn_cap(img, 12, 3)

    # 5. Row 2 (Middle 2) Acorns: x=8..15 and x=16..23, cap y=9..12, nut y=13..17
    draw_acorn_nut(img, 8, 9)
    draw_acorn_nut(img, 16, 9)

    # Mid sloped green bent-twig rails hugging Row 2 nuts
    for step in range(6):
        y = 11 + step
        lx = 9 - (step * 3) // 4
        rx = 22 + (step * 3) // 4
        px(img, lx - 1, y, col("foliage", 0))
        px(img, lx, y, col("foliage", 5))
        px(img, lx + 1, y, col("foliage", 4))
        vline(img, lx - 1, y + 1, y + 3, col("foliage", 2))
        vline(img, lx, y + 1, y + 2, col("foliage", 3))
        px(img, lx - 1, y + 4, col("foliage", 0))

        px(img, rx - 1, y, col("foliage", 2))
        px(img, rx, y, col("foliage", 4))
        px(img, rx + 1, y, col("foliage", 0))
        vline(img, rx + 1, y + 1, y + 3, col("foliage", 1))
        vline(img, rx, y + 1, y + 2, col("foliage", 2))
        px(img, rx + 1, y + 4, col("foliage", 0))

    # Middle 2 acorn caps protrude cleanly above the sloped green rims
    draw_acorn_cap(img, 8, 9)
    draw_acorn_cap(img, 16, 9)

    # 6. Row 3 (Front 3) Acorns: x=4..11, 12..19, 20..27, cap y=15..18, nut y=19..23
    draw_acorn_nut(img, 4, 15)
    draw_acorn_nut(img, 12, 15)
    draw_acorn_nut(img, 20, 15)

    # Lower sloped green rails curving into the rounded bent-twig front corners
    for step in range(6):
        y = 17 + step
        lx = 5 - (step * 3) // 5
        rx = 26 + (step * 3) // 5
        px(img, lx - 1, y, col("foliage", 0))
        px(img, lx, y, col("foliage", 5))
        px(img, lx + 1, y, col("foliage", 3))
        vline(img, lx - 1, y + 1, min(26, y + 4), col("foliage", 2))
        px(img, lx - 1, min(27, y + 5), col("foliage", 0))

        px(img, rx - 1, y, col("foliage", 2))
        px(img, rx, y, col("foliage", 3))
        px(img, rx + 1, y, col("foliage", 0))
        vline(img, rx + 1, y + 1, min(26, y + 4), col("foliage", 1))
        px(img, rx + 1, min(27, y + 5), col("foliage", 0))

    # Front 3 acorn caps protrude boldly above the low green rim (leaving 3px of glossy nut visible too!)
    draw_acorn_cap(img, 4, 15)
    draw_acorn_cap(img, 12, 15)
    draw_acorn_cap(img, 20, 15)

    # 7. Low green bent-twig front horizontal bar (top plane y=22..23, front bark face y=24..27, outline y=28)
    # Rounded bent-left corner (x=1..4, y=21..27) & bent-right corner (x=27..30, y=21..27)
    vline(img, 1, 22, 26, col("foliage", 0))
    vline(img, 30, 22, 26, col("foliage", 0))

    # Top plane of front green twig rim (y=22..23)
    hline(img, 3, 28, 22, col("foliage", 2))
    # Lit top ridge of the bent green shoot
    hline(img, 2, 23, 23, col("foliage", 5))
    hline(img, 5, 16, 23, col("foliage", 6))
    hline(img, 24, 29, 23, col("foliage", 4))
    px(img, 2, 22, col("foliage", 5))
    px(img, 29, 22, col("foliage", 3))

    # Front face of bent-twig bar (y=24..27) showing curved shoot striations & twig knot lashing
    hline(img, 2, 24, 24, col("foliage", 4))
    hline(img, 25, 29, 24, col("foliage", 3))

    hline(img, 2, 22, 25, col("foliage", 3))
    hline(img, 23, 29, 25, col("foliage", 2))

    hline(img, 2, 20, 26, col("foliage", 2))
    hline(img, 21, 29, 26, col("foliage", 1))

    hline(img, 3, 28, 27, col("foliage", 1))
    hline(img, 3, 28, 28, col("foliage", 0))
    px(img, 2, 27, col("foliage", 0))
    px(img, 29, 27, col("foliage", 0))

    # Bent-twig bark texture knots & intertwined shoot lashing on front face (x=19..22)
    hline(img, 7, 11, 25, col("foliage", 4))
    hline(img, 13, 17, 26, col("foliage", 3))
    px(img, 9, 24, col("moss", 4))
    # Lashing bind where the bent green twig closes the triangle
    for dy, sx in enumerate([19, 20, 20, 21]):
        px(img, sx, 23 + dy, col("moss", 4))
        px(img, sx + 1, 23 + dy, col("moss", 2))
        px(img, sx + 2, 23 + dy, col("foliage", 1))

    # Tiny sprouting leaf bud on the left bent-twig corner
    px(img, 1, 20, col("foliage", 0))
    px(img, 2, 19, col("foliage", 0))
    px(img, 3, 20, col("foliage", 0))
    px(img, 2, 20, col("foliage", 6))
    px(img, 2, 21, col("foliage", 5))

    return img


def draw_vinyl_record(
    img: Image.Image,
    cx_left: int,
    y_top: int,
    row_widths: list[int],
    total_w: int,
    label_ramp: str,
    y_clip: int = 17,
) -> None:
    """Draws a crisp pixel-circle dark vinyl record clipped at y_clip (front lip)."""
    for dy, w in enumerate(row_widths):
        y = y_top + dy
        if y > y_clip:
            break
        pad = (total_w - w) // 2
        x1 = cx_left + pad
        x2 = x1 + w - 1
        # Dark vinyl base
        hline(img, x1, x2, y, col("kuro", 1))
        # Outer dark vinyl outline
        px(img, x1, y, col("kuro", 0))
        px(img, x2, y, col("kuro", 0))
        if dy == 0:
            hline(img, x1, x2, y, col("kuro", 0))
        elif dy == 1:
            px(img, x1 + 1, y, col("kuro", 0))
            px(img, x2 - 1, y, col("kuro", 0))
            # Subtle inner rim highlight
            if x1 + 2 <= x2 - 2:
                hline(img, x1 + 2, x2 - 2, y, col("kuro", 2))

    # Concentric groove shading & diagonal specular vinyl sheen
    mid_x = cx_left + total_w // 2
    mid_y = y_top + len(row_widths) // 2
    for dy in range(2, len(row_widths)):
        y = y_top + dy
        if y > y_clip:
            break
        w = row_widths[dy]
        pad = (total_w - w) // 2
        x1 = cx_left + pad + 1
        x2 = cx_left + pad + w - 2
        for x in range(x1, x2 + 1):
            dx = x - mid_x
            ry = y - mid_y
            # Diagonal glossy vinyl highlight cone (top-left to bottom-right)
            if dx + 1 <= ry <= dx + 2 and dx < -1:
                px(img, x, y, col("kuro", 5))
            elif dx == ry and dx < 0:
                px(img, x, y, col("kuro", 6))
            elif -dx - 1 <= ry <= -dx and dx > 1 and ry < 0:
                px(img, x, y, col("kuro", 4))
            elif (dx * dx + ry * ry) in (9, 10, 11, 16, 17):
                px(img, x, y, col("kuro", 2))

    # Circular colorful record center label + dark spindle hole
    lx1 = cx_left + (total_w // 2) - 2
    ly1 = mid_y - 1
    for ly in range(ly1, min(y_clip, ly1 + 3) + 1):
        for lx in range(lx1, lx1 + 4):
            # Round off corners of 4x4 label if full height
            if (lx in (lx1, lx1 + 3)) and (ly in (ly1, ly1 + 3)):
                continue
            shade = 4 if (lx < lx1 + 2 and ly <= ly1 + 1) else 3
            px(img, lx, ly, col(label_ramp, shade))

    # Spindle hole in center
    if mid_y <= y_clip:
        px(img, cx_left + (total_w // 2) - 1, mid_y, col("kuro", 0))


def build_buttercup_record_case() -> Image.Image:
    """32x32 px: A buttercup-yellow carrying case sits open on stubby feet,
    with three dark circular records rising above the front lip and a broad leaf handle on the lid."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on ground
    hline(img, 4, 27, 29, col("asphalt", 0))
    hline(img, 5, 26, 30, col("pavement", 0))

    # Hint of rear stubby feet peeking out at back-left and back-right base corners
    rect(img, 3, 22, 4, 24, col("darkwood", 0))
    px(img, 3, 23, col("wood", 3))
    rect(img, 27, 22, 28, 24, col("darkwood", 0))
    px(img, 27, 23, col("wood", 2))

    # 2. Open Lid tilted back at rear of case (x=5..26, y=4..14)
    # Lid outline
    hline(img, 6, 25, 4, col("yellow", 0))
    vline(img, 5, 5, 13, col("yellow", 0))
    vline(img, 26, 5, 13, col("yellow", 0))

    # Foreshortened top plane of tilted-back buttercup lid (y=5..8)
    hline(img, 6, 20, 5, col("yellow", 5))
    hline(img, 21, 25, 5, col("yellow", 4))
    hline(img, 6, 18, 6, col("yellow", 4))
    hline(img, 19, 25, 6, col("yellow", 3))
    hline(img, 6, 16, 7, col("yellow", 4))
    hline(img, 17, 25, 7, col("yellow", 3))
    hline(img, 6, 25, 8, col("yellow", 2))

    # Open lid inner frame & deep plum/burgundy velvet lining (y=9..13)
    rect(img, 6, 9, 25, 13, col("yellow", 3))
    vline(img, 25, 9, 13, col("yellow", 2))
    rect(img, 7, 9, 24, 13, col("rooftile", 0))
    hline(img, 7, 24, 9, col("red", 0))
    vline(img, 7, 9, 13, col("red", 0))

    # 3. Broad Leaf Handle arched across the top of the lid (x=8..24, y=1..6)
    # Shaded gap under the arched handle on the lid top (x=11..20, y=5)
    hline(img, 11, 20, 5, col("yellow", 1))
    hline(img, 12, 19, 6, col("yellow", 2))

    # Left & right petiole/stem mounts anchored to lid with tiny brass rivets
    rect(img, 8, 4, 10, 6, col("foliage", 0))
    px(img, 9, 5, col("foliage", 3))
    px(img, 9, 6, col("cream", 6))  # left rivet

    rect(img, 21, 4, 23, 6, col("foliage", 0))
    px(img, 22, 5, col("foliage", 2))
    px(img, 22, 6, col("yellow", 5))  # right rivet

    # Broad arched green leaf blade (y=1..4, x=9..24, tapering to a curled leaf tip at right)
    hline(img, 11, 20, 1, col("foliage", 0))
    hline(img, 9, 22, 2, col("foliage", 0))
    hline(img, 9, 24, 3, col("foliage", 0))
    hline(img, 10, 21, 4, col("foliage", 0))
    px(img, 24, 2, col("foliage", 0))

    # Lush broad leaf blade volume + bright midrib vein
    hline(img, 11, 19, 2, col("foliage", 5))
    px(img, 10, 2, col("foliage", 4))
    px(img, 20, 2, col("foliage", 4))
    px(img, 21, 2, col("foliage", 3))

    hline(img, 10, 21, 3, col("foliage", 3))
    px(img, 22, 3, col("foliage", 4))
    px(img, 23, 3, col("foliage", 5))  # curled leaf tip highlight

    # Bright central leaf vein arching across the handle
    px(img, 10, 3, col("foliage", 5))
    hline(img, 12, 18, 2, col("foliage", 6))
    px(img, 19, 3, col("foliage", 5))
    px(img, 20, 3, col("foliage", 5))
    # Lateral leaf shading on lower edge of blade
    hline(img, 12, 19, 3, col("foliage", 4))
    px(img, 14, 3, col("foliage", 3))
    px(img, 17, 3, col("foliage", 3))

    # 4. Lower Box Open Interior Cavity & Side Rims (x=4..27, y=13..18)
    rect(img, 4, 13, 27, 18, col("yellow", 0))
    # Left top side rim (lit)
    vline(img, 5, 14, 17, col("yellow", 5))
    # Right top side rim (shaded)
    vline(img, 26, 14, 17, col("yellow", 3))
    # Deep interior record well
    rect(img, 6, 13, 25, 17, col("ink", 0))
    hline(img, 6, 25, 13, col("rooftile", 0))
    # Brass lid-stay hinges on left and right inner corners
    vline(img, 6, 12, 14, col("straw", 4))
    px(img, 6, 12, col("cream", 6))
    vline(img, 25, 12, 14, col("straw", 3))
    px(img, 25, 12, col("straw", 5))

    # 5. Three Dark Circular Records rising clearly above the front lip (y_clip = 17, lip at y=18)
    # Left circular record (10px circle x=5..14, top at y=11)
    circle_10 = [4, 8, 10, 10, 10, 10, 8, 4]
    draw_vinyl_record(img, cx_left=5, y_top=11, row_widths=circle_10, total_w=10, label_ramp="teal", y_clip=17)

    # Right circular record (10px circle x=17..26, top at y=11)
    draw_vinyl_record(img, cx_left=17, y_top=11, row_widths=circle_10, total_w=10, label_ramp="green", y_clip=17)

    # Center circular record (12px circle x=10..21, top at y=9, overlapping slightly in front)
    circle_12 = [4, 8, 10, 10, 12, 12, 12, 12, 10, 10, 8, 4]
    draw_vinyl_record(img, cx_left=10, y_top=9, row_widths=circle_12, total_w=12, label_ramp="red", y_clip=17)

    # 6. Buttercup-Yellow Case Front Lip & Front Face (x=4..27, y=18..27)
    # Outline of lower box
    vline(img, 4, 18, 26, col("yellow", 0))
    vline(img, 27, 18, 26, col("yellow", 0))
    hline(img, 5, 26, 27, col("yellow", 0))

    # Crisp lit front lip (y=18) contrasting sharply against the three dark records above it
    hline(img, 5, 20, 18, col("yellow", 5))
    hline(img, 21, 26, 18, col("yellow", 4))

    # Front face body (y=19..26) shaded top-left to bottom-right
    for y in range(19, 27):
        for x in range(5, 27):
            if y == 19 and x < 19:
                c = col("yellow", 4)
            elif x <= 9 and y <= 23:
                c = col("yellow", 4)
            elif x >= 24 or y == 26:
                c = col("yellow", 1) if (x >= 25 and y >= 24) else col("yellow", 2)
            elif x >= 21 or y == 25:
                c = col("yellow", 2)
            else:
                c = col("yellow", 3)
            px(img, x, y, c)

    # Subtle stitched molding line across lower front face
    hline(img, 8, 20, 24, col("yellow", 2))
    hline(img, 8, 18, 25, col("yellow", 4))

    # Warm tan leather corner protectors at bottom-left and bottom-right
    for cx, is_left in [(4, True), (24, False)]:
        rect(img, cx, 24, cx + 3, 27, col("wood", 0))
        if is_left:
            px(img, cx + 1, 25, col("floorwood", 4))
            px(img, cx + 2, 25, col("floorwood", 3))
            px(img, cx + 1, 26, col("floorwood", 3))
            px(img, cx + 2, 26, col("floorwood", 2))
        else:
            px(img, cx + 1, 25, col("floorwood", 3))
            px(img, cx + 2, 25, col("floorwood", 2))
            px(img, cx + 1, 26, col("floorwood", 2))
            px(img, cx + 2, 26, col("floorwood", 1))

    # Center brass gramophone-case clasp/latch (x=14..17, y=19..23)
    rect(img, 14, 19, 17, 23, col("yellow", 0))
    px(img, 15, 19, col("cream", 6))
    px(img, 16, 19, col("orange", 4))
    px(img, 15, 20, col("orange", 5))
    px(img, 16, 20, col("orange", 3))
    px(img, 15, 21, col("yellow", 0))  # keyhole
    px(img, 16, 21, col("orange", 3))
    px(img, 15, 22, col("orange", 4))
    px(img, 16, 22, col("orange", 2))

    # 7. Front Stubby Bun Feet (x=5..8, y=27..29 and x=23..26, y=27..29)
    # Front-left stubby foot
    rect(img, 5, 27, 8, 29, col("darkwood", 0))
    px(img, 6, 27, col("wood", 5))
    px(img, 7, 27, col("wood", 4))
    px(img, 6, 28, col("wood", 4))
    px(img, 7, 28, col("wood", 2))

    # Front-right stubby foot
    rect(img, 23, 27, 26, 29, col("darkwood", 0))
    px(img, 24, 27, col("wood", 4))
    px(img, 25, 27, col("wood", 3))
    px(img, 24, 28, col("wood", 3))
    px(img, 25, 28, col("wood", 1))

    return img


def draw_seed_foot(img: Image.Image, x0: int, y0: int, w: int, h: int, is_lit: bool) -> None:
    """Draws a plump striped botanical seed foot (sunflower/apple seed style)."""
    rect(img, x0, y0, x0 + w - 1, y0 + h - 1, col("darkwood", 0))
    # Clear outer corners for plump rounded seed shape
    px(img, x0, y0, (0, 0, 0, 0))
    px(img, x0 + w - 1, y0, (0, 0, 0, 0))
    px(img, x0, y0 + h - 1, (0, 0, 0, 0))
    px(img, x0 + w - 1, y0 + h - 1, (0, 0, 0, 0))

    for dy in range(1, h - 1):
        for dx in range(1, w - 1):
            if dx == 1 and dy == 1:
                c = col("straw", 5 if is_lit else 3)  # pale seed stripe highlight
            elif dx == 2 and dy == 2 and w >= 5:
                c = col("straw", 4 if is_lit else 2)  # longitudinal seed stripe
            elif dx <= (w - 1) // 2:
                c = col("wood", 5 if is_lit else 3)
            else:
                c = col("wood", 3 if is_lit else 2)
            px(img, x0 + dx, y0 + dy, c)


def build_fairy_matchbox_trundle() -> Image.Image:
    """48x32 px: A red matchbox sleeve rests on four seed feet,
    with its drawer pulled forward into a bed holding a moss pillow and a folded violet petal."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadows under all four seed feet and pulled-forward trundle drawer
    rect(img, 2, 15, 6, 16, col("asphalt", 0))
    rect(img, 41, 15, 45, 16, col("asphalt", 0))
    rect(img, 4, 24, 9, 25, col("asphalt", 0))
    rect(img, 38, 24, 43, 25, col("asphalt", 0))
    rect(img, 9, 28, 38, 29, col("asphalt", 0))
    hline(img, 11, 36, 30, col("pavement", 0))

    # 2. Back Two Seed Feet peeking cleanly under back-left and back-right corners of sleeve
    draw_seed_foot(img, 1, 11, 5, 5, is_lit=True)
    draw_seed_foot(img, 42, 11, 5, 5, is_lit=False)

    # 3. Red Matchbox Sleeve (x=5..42, y=2..20)
    # Top plane of red sleeve (y=2..11)
    rect(img, 5, 2, 42, 11, col("red", 0))
    rect(img, 6, 3, 41, 10, col("red", 3))
    hline(img, 6, 34, 3, col("red", 4))
    vline(img, 6, 3, 10, col("red", 4))
    px(img, 6, 3, col("red", 5))
    vline(img, 40, 3, 10, col("red", 2))
    vline(img, 41, 3, 10, col("red", 1))
    hline(img, 6, 41, 10, col("red", 2))

    # Classic Vintage Matchbox Top Label (x=9..38, y=4..9)
    rect(img, 9, 4, 38, 9, col("cream", 4))
    hline(img, 9, 37, 4, col("cream", 5))
    vline(img, 9, 4, 8, col("cream", 5))
    hline(img, 10, 38, 9, col("cream", 3))
    vline(img, 38, 5, 9, col("cream", 3))

    # Inner dark-burgundy label plaque with matchstick & flame icon
    rect(img, 11, 5, 36, 8, col("red", 1))
    for gx, gy in [(12, 5), (12, 8), (35, 5), (35, 8)]:
        px(img, gx, gy, col("yellow", 4))
    # Matchstick shaft
    hline(img, 16, 25, 6, col("cream", 5))
    hline(img, 16, 25, 7, col("cedar", 4))
    # Red match head
    rect(img, 26, 6, 27, 7, col("red", 4))
    # Glowing match flame
    rect(img, 28, 5, 31, 7, col("orange", 4))
    px(img, 28, 5, col("red", 3))
    px(img, 31, 5, col("red", 1))
    hline(img, 28, 30, 6, col("yellow", 4))
    px(img, 29, 6, col("yellow", 5))

    # Sleeve front pillars/cheeks framing the pulled-out drawer (x=5..8 and x=39..42, y=11..20)
    # Left red pillar
    rect(img, 5, 11, 8, 20, col("red", 0))
    rect(img, 6, 11, 7, 19, col("red", 3))
    vline(img, 8, 11, 19, col("cream", 4))  # crisp cardboard sleeve ply edge
    # Gritty dark match-striker strip patch on front-left cheek
    rect(img, 6, 13, 7, 18, col("darkwood", 1))
    px(img, 6, 14, col("brick", 2))
    px(img, 7, 15, col("wood", 3))
    px(img, 6, 17, col("wood", 3))
    px(img, 7, 18, col("brick", 1))

    # Right red pillar (shaded)
    rect(img, 39, 11, 42, 20, col("red", 0))
    rect(img, 40, 11, 41, 19, col("red", 1))
    vline(img, 39, 11, 19, col("cream", 2))  # inner cardboard ply edge
    # Gritty dark match-striker strip patch on front-right cheek
    rect(img, 40, 13, 41, 18, col("darkwood", 0))
    px(img, 40, 14, col("brick", 1))
    px(img, 41, 16, col("darkwood", 2))
    px(img, 40, 17, col("wood", 2))

    # Upper front overhang lip of sleeve opening casting shadow onto rear of drawer
    hline(img, 8, 39, 11, col("cream", 3))
    hline(img, 9, 38, 12, col("red", 0))

    # 4. Front Two Seed Feet supporting front-left and front-right corners of red sleeve
    draw_seed_foot(img, 4, 20, 5, 5, is_lit=True)
    draw_seed_foot(img, 39, 20, 5, 5, is_lit=False)

    # 5. Pulled-Forward Matchbox Drawer / Trundle Bed (x=9..38, y=13..28)
    # Left & right cardboard drawer side rims
    vline(img, 9, 13, 27, col("cedar", 0))
    vline(img, 10, 13, 21, col("cedar", 5))
    vline(img, 37, 13, 21, col("cedar", 3))
    vline(img, 38, 13, 27, col("cedar", 0))

    # Cozy fairy mattress / woven cream linen sheet inside bed (x=11..36, y=13..21)
    rect(img, 11, 13, 36, 21, col("cream", 4))
    hline(img, 11, 36, 13, col("cream", 2))  # sleeve overhang shadow
    hline(img, 11, 36, 14, col("cream", 3))
    vline(img, 11, 14, 21, col("cream", 5))

    # 6. Plump Tufted Moss Pillow on the left end of the bed (x=11..19, y=13..20)
    # Soft cast shadow from pillow onto sheet
    vline(img, 20, 14, 20, col("cream", 2))
    hline(img, 12, 19, 21, col("cream", 2))

    # Rounded moss pillow outline & lush tufted forest-moss shading
    rect(img, 11, 13, 19, 20, col("moss", 0))
    px(img, 11, 13, col("cream", 3))
    px(img, 19, 13, col("cream", 2))
    px(img, 11, 20, col("cream", 4))
    px(img, 19, 20, col("cream", 2))

    for y in range(14, 20):
        for x in range(12, 19):
            if x == 18 or y == 19:
                c = col("moss", 1) if (x == 18 and y >= 18) else col("moss", 2)
            elif x <= 15 and y <= 16:
                c = col("moss", 4)
            else:
                c = col("moss", 3)
            px(img, x, y, c)

    # Organic spongy moss tufts & tiny vibrant sprout highlights
    for mx, my in [(13, 14), (15, 14), (12, 15), (14, 16), (16, 15)]:
        px(img, mx, my, col("moss", 5))
    px(img, 13, 15, col("foliage", 5))
    px(img, 15, 17, col("foliage", 4))
    px(img, 17, 16, col("moss", 4))
    px(img, 14, 18, col("moss", 2))

    # 7. Drawer Front Face (x=9..38, y=22..27) — drawn before petal tip overhang so petal drapes softly
    hline(img, 10, 23, 22, col("cedar", 6))
    hline(img, 24, 37, 22, col("cedar", 5))
    hline(img, 9, 38, 27, col("cedar", 0))

    for y in range(23, 27):
        for x in range(10, 38):
            if y == 26:
                c = col("cedar", 1) if x >= 28 else col("cedar", 2)
            elif x <= 18:
                c = col("cedar", 5) if y == 23 else col("cedar", 4)
            elif x <= 29:
                c = col("cedar", 4) if y == 23 else col("cedar", 3)
            else:
                c = col("cedar", 3) if y == 23 else col("cedar", 2)
            px(img, x, y, c)

    # Authentic folded kraft-cardboard matchbox tray end-flap seams on front face
    for step in range(4):
        px(img, 14 - step, 23 + step, col("cedar", 2))
        px(img, 15 - step, 23 + step, col("cedar", 5))
        px(img, 33 + step, 23 + step, col("cedar", 1))
        px(img, 32 + step, 23 + step, col("cedar", 4))

    # Tiny seed/wood button drawer pull in center front (x=23..24, y=24..25)
    rect(img, 23, 24, 24, 25, col("darkwood", 1))
    px(img, 23, 24, col("cream", 5))
    px(img, 24, 24, col("floorwood", 4))
    px(img, 23, 25, col("floorwood", 3))

    # 8. Folded Violet Petal blanket covering middle & right of bed (x=21..36, y=13..22)
    # Designed with a turned-back pale lilac fold cuff on the left & scalloped bilobed petal margin on right
    for y in range(13, 23):
        # Diagonal fold cuff shifts gently from x=22..25 at top to x=20..23 at bottom
        shift = (y - 13) // 4
        x_left = 22 - shift
        # Bilobed sweetheart violet petal margin on right (x_right up to 36, notched at y=17)
        if y in (13, 22):
            x_right = 33
        elif y in (14, 21):
            x_right = 35
        elif y == 17:
            x_right = 35  # sweetheart petal notch
        else:
            x_right = 36

        if y == 22:
            # Soft curved petal corner draping 1px over front drawer lip (x=22..31)
            hline(img, 22, 31, 22, col("ink", 0))
            hline(img, 23, 25, 22, col("navy", 4))
            hline(img, 26, 30, 22, col("navy", 3))
            continue

        for x in range(x_left, x_right + 1):
            # Dark violet petal outline
            if y == 13:
                px(img, x, y, col("ink", 1))
            elif x == x_left:
                px(img, x, y, col("ink", 1))
            elif x == x_right or (y == 21 and x >= 32):
                px(img, x, y, col("ink", 0))
            # Turned-back pale lilac-violet petal underside cuff (3px wide band)
            elif x <= x_left + 2:
                if x == x_left + 1 and y <= 18:
                    px(img, x, y, col("white", 2))
                elif y >= 19:
                    px(img, x, y, col("navy", 5))
                else:
                    px(img, x, y, col("white", 1))
            # Crisp dark-violet crease line immediately behind the turned-back fold
            elif x == x_left + 3:
                px(img, x, y, col("ink", 1) if y >= 17 else col("navy", 2))
            # Main rich sweet-violet upper petal body
            else:
                if y >= 20 or x >= x_right - 1:
                    px(img, x, y, col("ink", 2) if y == 21 else col("navy", 3))
                elif y <= 16 and x <= 31:
                    px(img, x, y, col("navy", 4))
                else:
                    px(img, x, y, col("navy", 3))

    # Delicate radiating lilac petal veins & soft sheen on the upper violet petal surface
    hline(img, 26, 32, 15, col("navy", 5))
    px(img, 33, 14, col("navy", 5))
    px(img, 27, 15, col("white", 1))

    hline(img, 25, 30, 17, col("ink", 2))  # subtle central petal flute leading to notch
    hline(img, 25, 32, 18, col("navy", 5))
    px(img, 33, 19, col("navy", 5))
    px(img, 26, 18, col("white", 1))

    # Crisp bottom outline of petal where it meets front tray rim
    hline(img, 20, 22, 21, col("ink", 0))
    hline(img, 31, 35, 21, col("ink", 0))

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-acorn-billiard-rack", (32, 32), build_acorn_billiard_rack()),
        ("fa-buttercup-gramophone-record-case", (32, 32), build_buttercup_record_case()),
        ("fa-fairy-matchbox-trundle", (48, 32), build_fairy_matchbox_trundle()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_image(image, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        image.save(out_path, format="PNG")


if __name__ == "__main__":
    main()