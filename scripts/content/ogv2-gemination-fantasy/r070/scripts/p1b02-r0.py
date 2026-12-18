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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 <= x1:
        draw.rectangle([x0, y, x1, y], fill=color)


def rect(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_split_pomegranate_rinds() -> Image.Image:
    """32x16: Three emptied crimson pomegranate halves cup-side up, broad cream interiors, one jagged crown pointing forward."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    M = RAMP["maple"]
    R = RAMP["red"]
    C = RAMP["cream"]
    INK = RAMP["ink"]

    # Soft opaque ground contact shadows under the three halves and crown
    rect(draw, 3, 10, 11, 11, INK[1])
    rect(draw, 4, 10, 10, 11, INK[0])
    px(img, 2, 10, INK[1])

    rect(draw, 20, 10, 28, 11, INK[1])
    rect(draw, 21, 10, 27, 11, INK[0])
    px(img, 29, 10, INK[1])

    rect(draw, 10, 13, 21, 14, INK[1])
    rect(draw, 11, 13, 20, 14, INK[0])
    hspan(draw, 14, 17, 15, INK[1])
    hspan(draw, 15, 16, 15, INK[0])

    # --- 1. Back-left emptied pomegranate half (x=1..13, y=1..10) ---
    draw.polygon([(4, 1), (10, 1), (13, 3), (13, 7), (11, 9), (9, 10), (5, 10), (3, 9), (1, 7), (1, 3)], fill=M[0])
    hspan(draw, 2, 12, 2, M[0])
    hspan(draw, 2, 12, 8, M[0])

    # Crimson outer bowl & skin rim
    hspan(draw, 3, 11, 2, M[3])
    px(img, 3, 2, M[4])
    px(img, 11, 2, M[2])
    for y in range(3, 7):
        px(img, 2, y, M[4] if y != 4 else M[5])
        px(img, 12, y, M[2] if y < 6 else M[1])
    # Front crimson bowl (y=7..9)
    hspan(draw, 2, 12, 7, M[3])
    px(img, 2, 7, M[4])
    px(img, 3, 7, M[5])
    px(img, 4, 7, R[3])
    px(img, 5, 7, M[4])
    hspan(draw, 9, 11, 7, M[2])
    px(img, 12, 7, M[1])

    hspan(draw, 3, 11, 8, M[2])
    px(img, 3, 8, M[4])
    hspan(draw, 4, 6, 8, M[3])
    hspan(draw, 9, 11, 8, M[1])

    hspan(draw, 4, 10, 9, M[1])
    hspan(draw, 4, 6, 9, M[2])

    # Broad hollowed cream pith interior (3/4 top cup plane, y=2..6)
    hspan(draw, 4, 10, 2, C[4])
    hspan(draw, 3, 11, 3, C[4])
    hspan(draw, 3, 11, 4, C[4])
    hspan(draw, 4, 10, 5, C[4])
    hspan(draw, 5, 9, 6, C[4])
    # Concave cup shading (inner left cavity shadow, sunlit right pith wall & septum ridges)
    px(img, 4, 2, C[3])
    px(img, 3, 3, C[2])
    px(img, 4, 3, C[3])
    px(img, 5, 3, C[2])
    px(img, 3, 4, C[2])
    px(img, 4, 4, C[3])
    px(img, 5, 4, C[3])
    px(img, 4, 5, C[3])
    # Pale pith membrane septum ridges & sunlit right interior
    for cx, cy in [(6, 2), (6, 3), (6, 4), (7, 5), (5, 6), (6, 6)]:
        px(img, cx, cy, C[5])
    px(img, 6, 4, C[6])
    for cx, cy in [(9, 2), (10, 3), (11, 3), (10, 4), (11, 4), (9, 5), (10, 5)]:
        px(img, cx, cy, C[5])
    px(img, 10, 3, C[6])
    px(img, 9, 4, C[6])
    px(img, 8, 3, C[3])
    px(img, 8, 4, C[3])
    px(img, 8, 6, C[3])
    px(img, 9, 6, C[3])

    # --- 2. Back-right emptied pomegranate half (x=18..30, y=1..10) ---
    draw.polygon([(21, 1), (27, 1), (30, 3), (30, 7), (28, 9), (26, 10), (22, 10), (20, 9), (18, 7), (18, 3)], fill=M[0])
    hspan(draw, 19, 29, 2, M[0])
    hspan(draw, 19, 29, 8, M[0])

    for y in range(3, 7):
        px(img, 19, y, M[4])
        px(img, 29, y, M[2] if y < 5 else M[1])
    px(img, 20, 2, M[4])
    px(img, 28, 2, M[2])

    # Front crimson bowl (y=7..9)
    hspan(draw, 19, 29, 7, M[3])
    px(img, 19, 7, M[4])
    px(img, 20, 7, M[5])
    px(img, 21, 7, R[3])
    hspan(draw, 25, 27, 7, M[2])
    hspan(draw, 28, 29, 7, M[1])

    hspan(draw, 20, 28, 8, M[2])
    hspan(draw, 20, 22, 8, M[3])
    hspan(draw, 26, 28, 8, M[1])

    hspan(draw, 21, 27, 9, M[1])
    hspan(draw, 21, 23, 9, M[2])

    # Broad hollowed cream pith interior (y=2..6)
    hspan(draw, 21, 27, 2, C[4])
    hspan(draw, 20, 28, 3, C[4])
    hspan(draw, 20, 28, 4, C[4])
    hspan(draw, 21, 27, 5, C[4])
    hspan(draw, 22, 26, 6, C[4])
    # Concave cup shading & pith ridges
    px(img, 21, 2, C[3])
    px(img, 20, 3, C[2])
    px(img, 21, 3, C[2])
    px(img, 22, 3, C[3])
    px(img, 20, 4, C[2])
    px(img, 21, 4, C[3])
    px(img, 21, 5, C[3])
    for cx, cy in [(24, 2), (24, 3), (24, 4), (23, 5), (22, 6), (23, 6)]:
        px(img, cx, cy, C[5])
    px(img, 24, 3, C[6])
    for cx, cy in [(26, 2), (27, 3), (28, 3), (27, 4), (28, 4), (26, 5), (27, 5)]:
        px(img, cx, cy, C[5])
    px(img, 27, 3, C[6])
    px(img, 27, 4, C[6])
    px(img, 25, 3, C[3])
    px(img, 25, 4, C[3])
    px(img, 25, 6, C[3])
    px(img, 26, 6, C[3])

    # --- 3. Front-center overlapping half (x=8..23, y=4..15) with forward jagged crown ---
    draw.polygon([(11, 4), (20, 4), (23, 6), (23, 10), (21, 12), (10, 12), (8, 10), (8, 6)], fill=M[0])
    hspan(draw, 9, 22, 5, M[0])
    hspan(draw, 9, 22, 11, M[0])

    # Rim crimson skin around broad cream top plane
    px(img, 10, 5, M[4])
    px(img, 21, 5, M[2])
    for y in range(6, 10):
        px(img, 9, y, M[5] if y == 6 else M[4])
        px(img, 22, y, M[2] if y < 9 else M[1])
    px(img, 10, 9, M[5])
    px(img, 11, 9, M[4])
    px(img, 12, 9, R[3])
    px(img, 19, 9, M[3])
    px(img, 20, 9, M[2])
    px(img, 21, 9, M[2])

    # Broad hollowed cream interior (y=5..9, x=10..21)
    hspan(draw, 11, 20, 5, C[4])
    hspan(draw, 10, 21, 6, C[4])
    hspan(draw, 10, 21, 7, C[4])
    hspan(draw, 10, 21, 8, C[4])
    hspan(draw, 13, 18, 9, C[4])

    # Concave interior pockets & radial carpel pith walls
    for cx, cy in [(11, 5), (12, 5), (10, 6), (11, 6), (10, 7), (10, 8)]:
        px(img, cx, cy, C[3])
    px(img, 10, 6, C[2])
    px(img, 11, 6, C[2])
    for cx, cy in [(12, 6), (13, 6), (14, 6), (13, 7), (14, 7)]:
        px(img, cx, cy, C[3])
    for cx, cy in [(17, 6), (18, 6), (17, 7), (18, 7)]:
        px(img, cx, cy, C[4])
    # Central & transverse bright cream pith septa + sunlit inner-right wall
    for cx, cy in [(15, 5), (16, 5), (15, 6), (16, 6), (15, 7), (16, 7), (11, 7), (12, 7), (19, 7), (20, 7)]:
        px(img, cx, cy, C[5])
    px(img, 16, 5, C[6])
    px(img, 15, 6, C[6])
    px(img, 19, 6, C[6])
    px(img, 20, 6, C[6])
    px(img, 21, 6, C[5])
    px(img, 20, 7, C[6])
    px(img, 21, 7, C[5])
    px(img, 19, 5, C[5])
    px(img, 20, 5, C[5])
    # Thick front cream pith lip & blossom-throat notch leading into crown
    hspan(draw, 11, 14, 8, C[5])
    hspan(draw, 17, 20, 8, C[4])
    px(img, 21, 8, C[3])
    px(img, 15, 8, C[3])
    px(img, 16, 8, C[2])
    px(img, 13, 9, C[5])
    px(img, 14, 9, C[4])
    px(img, 15, 9, C[2])
    px(img, 16, 9, C[1])
    px(img, 17, 9, C[3])
    px(img, 18, 9, C[3])

    # Front crimson exterior bowl flanking the crown (y=10..11)
    hspan(draw, 9, 22, 10, M[3])
    px(img, 9, 10, M[4])
    px(img, 10, 10, M[5])
    px(img, 11, 10, R[3])
    px(img, 12, 10, M[3])
    hspan(draw, 19, 20, 10, M[2])
    hspan(draw, 21, 22, 10, M[1])

    hspan(draw, 10, 21, 11, M[2])
    px(img, 10, 11, M[3])
    hspan(draw, 20, 21, 11, M[1])

    # One jagged crimson calyx crown pointing forward (x=11..20, y=10..15)
    # Crown throat & neck crease at y=10..11
    px(img, 13, 10, M[1])
    px(img, 14, 10, M[4])
    px(img, 15, 10, M[1])
    px(img, 16, 10, M[0])
    px(img, 17, 10, M[3])
    px(img, 18, 10, M[1])

    px(img, 11, 11, M[0])
    px(img, 12, 11, M[4])
    px(img, 13, 11, M[3])
    px(img, 14, 11, M[1])
    px(img, 15, 11, M[4])
    px(img, 16, 11, M[3])
    px(img, 17, 11, M[1])
    px(img, 18, 11, M[3])
    px(img, 19, 11, M[2])
    px(img, 20, 11, M[0])

    # Three distinct jagged calyx teeth fanning forward with V-notches (y=12..15)
    # Left tooth (x=11..13 -> sharp tip at (11, 14))
    px(img, 11, 12, M[0])
    px(img, 12, 12, M[4])
    px(img, 13, 12, M[0])
    px(img, 11, 13, M[0])
    px(img, 12, 13, M[3])
    px(img, 13, 13, INK[0])
    px(img, 11, 14, M[0])

    # Center-front tooth (x=14..17 -> sharp tip at (15, 15))
    px(img, 14, 12, M[0])
    px(img, 15, 12, M[5])
    px(img, 16, 12, M[3])
    px(img, 17, 12, M[0])
    px(img, 14, 13, M[0])
    px(img, 15, 13, M[4])
    px(img, 16, 13, M[2])
    px(img, 17, 13, M[0])
    px(img, 14, 14, M[0])
    px(img, 15, 14, M[3])
    px(img, 16, 14, M[0])
    px(img, 15, 15, M[0])

    # Right tooth (x=18..20 -> sharp tip at (20, 14))
    px(img, 18, 12, M[0])
    px(img, 19, 12, M[3])
    px(img, 20, 12, M[0])
    px(img, 18, 13, INK[0])
    px(img, 19, 13, M[2])
    px(img, 20, 13, M[0])
    px(img, 20, 14, M[0])

    return img


def draw_rosewater_sprinkler_flask() -> Image.Image:
    """32x32: Squat rose-glass reservoir supporting a wide perforated copper rose tilted upward, thumb-sized pink glass bulb on front shoulder."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    P = RAMP["pink"]
    CU = RAMP["orange"]
    W = RAMP["white"]
    INK = RAMP["ink"]

    # --- 1. Soft opaque contact shadow under the squat flask foot ---
    hspan(draw, 8, 23, 28, INK[1])
    hspan(draw, 6, 25, 29, INK[1])
    hspan(draw, 8, 23, 29, INK[0])
    hspan(draw, 9, 22, 30, INK[1])
    hspan(draw, 11, 20, 30, INK[0])

    # --- 2. Squat rose-glass reservoir (y=13..28, x=4..27) ---
    body_spans = {
        13: (10, 21),
        14: (8, 23),
        15: (6, 25),
        16: (5, 26),
        17: (5, 26),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (8, 23),
        28: (10, 21),
    }

    # Fill outer glass outline in dark rose-plum P[0]
    for y, (x0, x1) in body_spans.items():
        hspan(draw, x0, x1, y, P[0])

    # Interior fill of squat reservoir before highlights & liquid refraction
    interior_spans = {
        14: (10, 21),
        15: (8, 23),
        16: (6, 25),
        17: (6, 25),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (5, 26),
        23: (6, 25),
        24: (6, 25),
        25: (8, 23),
    }
    for y, (x0, x1) in interior_spans.items():
        hspan(draw, x0, x1, y, P[3])

    # 3/4 Top shoulder plane (y=14..18): bright lit top-left shoulder sloping to P[2] on right
    for y in range(14, 19):
        x0, x1 = interior_spans[y]
        hspan(draw, x0, 15, y, P[4])
        hspan(draw, 16, x1 - 2, y, P[3])
        hspan(draw, x1 - 1, x1, y, P[2])
    hspan(draw, 8, 13, 15, P[5])
    hspan(draw, 7, 12, 16, P[5])
    hspan(draw, 7, 11, 17, P[5])

    # Internal rosewater liquid volume & 3/4 elliptical meniscus (y=19..25)
    # Meniscus ring at y=19..20
    hspan(draw, 6, 14, 19, P[4])
    hspan(draw, 15, 23, 19, P[3])
    hspan(draw, 24, 26, 19, P[2])
    hspan(draw, 6, 13, 20, P[5])
    hspan(draw, 14, 21, 20, P[4])
    hspan(draw, 22, 24, 20, P[3])
    hspan(draw, 25, 26, 20, P[1])

    # Deeper rosewater belly below meniscus (y=21..25)
    for y in range(21, 26):
        x0, x1 = interior_spans[y]
        hspan(draw, x0, 10, y, P[3])
        hspan(draw, 11, 19, y, P[2])
        hspan(draw, 20, x1, y, P[1])
    hspan(draw, 10, 18, 25, P[1])

    # Sweeping top-left specular glass window highlight & lower-right glass bounce light
    for gx, gy in [(8, 15), (9, 15), (7, 16), (6, 17), (6, 19), (6, 20)]:
        px(img, gx, gy, W[6])
    for gx, gy in [(6, 18), (7, 18), (7, 19), (6, 21), (7, 21), (7, 22)]:
        px(img, gx, gy, P[5])
    for gx, gy in [(7, 23), (8, 23), (8, 24)]:
        px(img, gx, gy, P[4])
    # Secondary translucent rim bounce on shaded lower-right curve
    for gx, gy in [(24, 22), (24, 23), (23, 24), (22, 24)]:
        px(img, gx, gy, P[3])

    # Flared squat glass foot ring (y=26..27)
    hspan(draw, 8, 23, 26, P[1])
    hspan(draw, 12, 19, 26, P[0])
    px(img, 9, 26, P[2])
    px(img, 10, 26, P[2])
    hspan(draw, 9, 12, 27, P[3])
    px(img, 10, 27, P[4])
    hspan(draw, 13, 16, 27, P[2])
    hspan(draw, 17, 20, 27, P[1])
    px(img, 21, 27, P[2])

    # Collar seating shadow on center of glass shoulder
    hspan(draw, 12, 18, 15, P[2])
    hspan(draw, 13, 17, 16, P[2])

    # --- 3. Thumb-sized pink glass bulb projecting from the front shoulder (x=14..21, y=16..22) ---
    # Cast shadow from projecting bulb onto front-right reservoir belly
    for sx, sy in [(17, 23), (18, 23), (19, 23), (20, 23), (21, 22), (22, 21)]:
        px(img, sx, sy, P[0] if sx in (19, 21) else P[1])

    # Constricted glass shoulder weld (x=14..16, y=16..19)
    px(img, 14, 16, P[2])
    px(img, 15, 16, P[1])
    px(img, 16, 16, P[0])
    px(img, 14, 17, P[3])
    px(img, 14, 18, P[2])
    px(img, 14, 19, P[1])

    # Rounded thumb-sized pink glass bulb overlapping front shoulder
    hspan(draw, 17, 19, 16, P[0])
    px(img, 15, 17, P[4])
    px(img, 16, 17, P[4])
    hspan(draw, 17, 18, 17, P[5])
    px(img, 19, 17, P[4])
    px(img, 20, 17, P[0])

    px(img, 15, 18, P[3])
    px(img, 16, 18, P[5])
    px(img, 17, 18, W[6])
    px(img, 18, 18, P[5])
    px(img, 19, 18, P[4])
    px(img, 20, 18, P[3])
    px(img, 21, 18, P[0])

    px(img, 15, 19, P[2])
    hspan(draw, 16, 18, 19, P[4])
    px(img, 19, 19, P[3])
    px(img, 20, 19, P[2])
    px(img, 21, 19, P[0])

    px(img, 15, 20, P[0])
    hspan(draw, 16, 18, 20, P[3])
    px(img, 19, 20, P[2])
    px(img, 20, 20, P[1])
    px(img, 21, 20, P[0])

    px(img, 16, 21, P[0])
    hspan(draw, 17, 19, 21, P[1])
    px(img, 17, 21, P[2])
    px(img, 20, 21, P[0])
    hspan(draw, 17, 19, 22, P[0])

    # --- 4. Copper collar & wide perforated copper rose tilted upward (x=8..23, y=1..15) ---
    # Molded copper collar seated on glass neck (y=12..15, x=12..18)
    hspan(draw, 13, 17, 15, CU[0])
    for y in (13, 14):
        px(img, 12, y, CU[0])
        px(img, 13, y, CU[4])
        px(img, 14, y, CU[5] if y == 14 else CU[4])
        px(img, 15, y, CU[3])
        px(img, 16, y, CU[2])
        px(img, 17, y, CU[1])
        px(img, 18, y, CU[0])

    # Wide tilted copper rose silhouette (y=1..12, tilted upward-right/forward)
    rose_spans = {
        1: (11, 16),
        2: (9, 19),
        3: (8, 21),
        4: (8, 22),
        5: (8, 23),
        6: (9, 23),
        7: (9, 23),
        8: (10, 22),
        9: (10, 21),
        10: (11, 20),
        11: (12, 19),
        12: (12, 18),
    }
    for y, (x0, x1) in rose_spans.items():
        hspan(draw, x0, x1, y, CU[0])

    # Conical copper funnel underside (y=7..12) tapering into collar
    px(img, 13, 12, CU[3])
    px(img, 14, 12, CU[2])
    hspan(draw, 15, 17, 12, CU[1])

    px(img, 13, 11, CU[4])
    px(img, 14, 11, CU[3])
    hspan(draw, 15, 16, 11, CU[2])
    hspan(draw, 17, 18, 11, CU[1])

    px(img, 12, 10, CU[4])
    px(img, 13, 10, CU[3])
    hspan(draw, 14, 16, 10, CU[2])
    hspan(draw, 17, 19, 10, CU[1])

    px(img, 11, 9, CU[4])
    px(img, 12, 9, CU[3])
    hspan(draw, 13, 15, 9, CU[2])
    hspan(draw, 16, 20, 9, CU[1])

    px(img, 11, 8, CU[4])
    px(img, 12, 8, CU[3])
    hspan(draw, 13, 16, 8, CU[1])

    px(img, 10, 7, CU[3])
    px(img, 11, 7, CU[1])

    # Wide tilted oval copper faceplate & rolled rim (y=2..8, ~45% top/tilted plane)
    # Row y=2: upper-left rolled copper rim
    hspan(draw, 11, 12, 2, CU[5])
    hspan(draw, 13, 16, 2, CU[4])
    px(img, 17, 2, CU[3])

    # Row y=3: rim + upper perforated dome
    px(img, 9, 3, CU[5])
    hspan(draw, 10, 18, 3, CU[4])
    px(img, 15, 3, CU[3])
    px(img, 19, 3, CU[3])

    # Row y=4
    px(img, 9, 4, CU[5])
    hspan(draw, 10, 15, 4, CU[4])
    hspan(draw, 16, 21, 4, CU[3])
    px(img, 20, 4, CU[4])

    # Row y=5
    px(img, 9, 5, CU[4])
    hspan(draw, 10, 17, 5, CU[3])
    px(img, 12, 5, CU[4])
    hspan(draw, 18, 22, 5, CU[2])
    hspan(draw, 20, 21, 5, CU[3])

    # Row y=6: front-left rolled rim + mid-lower perforated plate
    px(img, 10, 6, CU[4])
    px(img, 11, 6, CU[5])
    hspan(draw, 12, 15, 6, CU[3])
    hspan(draw, 16, 22, 6, CU[2])

    # Row y=7: front rolled rim sweep + lower-right plate
    hspan(draw, 12, 13, 7, CU[4])
    hspan(draw, 14, 15, 7, CU[3])
    hspan(draw, 16, 20, 7, CU[2])
    px(img, 21, 7, CU[3])
    px(img, 22, 7, CU[1])

    # Row y=8: lower-right rolled copper rim
    hspan(draw, 17, 19, 8, CU[3])
    px(img, 20, 8, CU[2])
    px(img, 21, 8, CU[1])

    # Crisp dark perforations across the wide tilted copper rose faceplate
    perforations = [
        (12, 3), (14, 3), (16, 3),
        (10, 4), (13, 4), (15, 4), (18, 4),
        (11, 5), (14, 5), (16, 5), (19, 5),
        (13, 6), (17, 6), (20, 6),
        (18, 7),
    ]
    for hx, hy in perforations:
        px(img, hx, hy, CU[0])

    return img


def draw_wax_dipped_pear() -> Image.Image:
    """16x16: Oversized green pear on broad base, bent stem above thick ivory wax cap with one rounded drip down front."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    F = RAMP["foliage"]
    C = RAMP["cream"]
    W = RAMP["wood"]
    INK = RAMP["ink"]

    # --- 1. Soft opaque contact shadow under the broad pear base ---
    px(img, 2, 14, INK[1])
    px(img, 3, 14, INK[0])
    px(img, 12, 14, INK[0])
    px(img, 13, 14, INK[1])
    hspan(draw, 4, 11, 15, INK[1])
    hspan(draw, 5, 10, 15, INK[0])

    # --- 2. Broad oversized green pear body (y=7..14, x=1..14) ---
    pear_spans = {
        7: (2, 13),
        8: (1, 14),
        9: (1, 14),
        10: (1, 14),
        11: (1, 14),
        12: (1, 14),
        13: (2, 13),
        14: (4, 11),
    }
    for y, (x0, x1) in pear_spans.items():
        hspan(draw, x0, x1, y, F[0])

    # Volumetric top-left lit green pear shading
    hspan(draw, 3, 12, 7, F[3])
    px(img, 3, 7, F[5])
    px(img, 12, 7, F[2])

    for y in range(8, 13):
        hspan(draw, 2, 5, y, F[4])
        hspan(draw, 6, 10, y, F[3])
        hspan(draw, 11, 12, y, F[2])
        px(img, 13, y, F[1])

    # Bright top-left pear highlight & rounded belly sheen
    for hx, hy in [(2, 8), (2, 9), (4, 8), (4, 9), (3, 10), (4, 10), (3, 11)]:
        px(img, hx, hy, F[5])
    px(img, 3, 8, F[6])
    px(img, 3, 9, F[6])
    px(img, 2, 12, F[3])
    px(img, 9, 12, F[2])
    px(img, 10, 12, F[2])
    px(img, 12, 11, F[1])
    px(img, 12, 12, F[1])
    # Subtle natural pear skin speckle
    px(img, 5, 11, F[3])
    px(img, 9, 10, F[4])

    # Lower base curve at y=13
    hspan(draw, 3, 5, 13, F[3])
    px(img, 3, 13, F[2])
    hspan(draw, 6, 9, 13, F[2])
    hspan(draw, 10, 12, 13, F[1])

    # Contact shadow cast by wax cap rim & front drip onto green pear
    px(img, 4, 8, F[3])
    px(img, 10, 8, F[2])
    px(img, 11, 8, F[2])
    px(img, 7, 11, F[2])
    px(img, 8, 11, F[1])

    # --- 3. Thick ivory wax cap (3/4 top plane y=2..5 + front skirt y=5..7 + one rounded front drip y=7..10) ---
    hspan(draw, 5, 10, 2, C[0])
    hspan(draw, 4, 11, 3, C[0])
    hspan(draw, 3, 12, 4, C[0])
    hspan(draw, 3, 12, 5, C[0])
    hspan(draw, 3, 12, 6, C[0])
    hspan(draw, 4, 11, 7, C[0])

    # 3/4 Top plane of ivory wax cap (y=3..5)
    px(img, 5, 3, C[6])
    px(img, 6, 3, C[5])
    px(img, 9, 3, C[3])
    px(img, 10, 3, C[4])

    px(img, 4, 4, C[6])
    px(img, 5, 4, C[6])
    px(img, 6, 4, C[5])
    px(img, 7, 4, C[4])
    px(img, 8, 4, C[5])
    px(img, 9, 4, C[5])
    px(img, 10, 4, C[4])
    px(img, 11, 4, C[3])

    # Front rim of thick ivory wax cap (y=5..7)
    px(img, 4, 5, C[5])
    px(img, 5, 5, C[6])
    hspan(draw, 6, 8, 5, C[5])
    hspan(draw, 9, 10, 5, C[4])
    px(img, 11, 5, C[2])

    px(img, 4, 6, C[4])
    px(img, 5, 6, C[3])
    hspan(draw, 6, 7, 6, C[5])
    px(img, 8, 6, C[4])
    px(img, 9, 6, C[3])
    px(img, 10, 6, C[2])
    px(img, 11, 6, C[1])

    px(img, 4, 7, C[1])
    px(img, 5, 7, C[0])
    px(img, 10, 7, C[0])
    px(img, 11, 7, C[0])

    # Single rounded wax drip flowing down the front center (x=5..9, y=7..10)
    # Neck at y=7
    px(img, 6, 7, C[1])
    px(img, 7, 7, C[5])
    px(img, 8, 7, C[4])
    px(img, 9, 7, C[0])
    # Rounded droplet bead swelling at y=8..9
    px(img, 5, 8, C[1])
    px(img, 6, 8, C[5])
    px(img, 7, 8, C[6])
    px(img, 8, 8, C[4])
    px(img, 9, 8, C[0])

    px(img, 5, 9, C[0])
    px(img, 6, 9, C[4])
    px(img, 7, 9, C[5])
    px(img, 8, 9, C[3])
    px(img, 9, 9, C[0])
    # Rounded drip tip at y=10
    px(img, 6, 10, C[0])
    px(img, 7, 10, C[2])
    px(img, 8, 10, C[0])

    # --- 4. Bent wooden stem rising from wax cap dimple (y=0..3, x=7..11) ---
    hspan(draw, 8, 10, 0, W[0])
    px(img, 7, 1, W[0])
    px(img, 8, 1, W[5])
    px(img, 9, 1, W[4])
    px(img, 10, 1, W[2])
    px(img, 11, 1, W[0])

    px(img, 7, 2, W[0])
    px(img, 8, 2, W[4])
    px(img, 9, 2, W[0])
    px(img, 10, 2, W[2])
    px(img, 11, 2, W[0])

    px(img, 7, 3, W[0])
    px(img, 8, 3, W[2])

    return img


def main() -> None:
    random.seed(16034)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-pomegranate-rinds", (32, 16), draw_split_pomegranate_rinds()),
        ("fa-rosewater-sprinkler-flask", (32, 32), draw_rosewater_sprinkler_flask()),
        ("fa-wax-dipped-pear", (16, 16), draw_wax_dipped_pear()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()