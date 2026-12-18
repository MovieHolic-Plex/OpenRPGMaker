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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


VALID_RGBS: set[tuple[int, int, int]] = set()
RAMPS: dict[str, list[tuple[int, int, int, int]]] = {}
for ramp_name, shades in PALETTE.items():
    RAMPS[ramp_name] = [hex_to_rgba(c) for c in shades]
    for rgba in RAMPS[ramp_name]:
        VALID_RGBS.add(rgba[:3])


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


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_sand_timer_bench() -> Image.Image:
    """fa-guardroom-sand-timer-bench (48x32):
    A thick black oak seat spans two squat bronze hourglasses,
    with a bright wedge of sand visible inside each pinched support.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    K = RAMPS["kuro"]
    BZ = RAMPS["yellow"]
    STW = RAMPS["straw"]
    GL = RAMPS["glass"]
    CR = RAMPS["cream"]
    INK = RAMPS["ink"]

    # 1. Soft opaque contact shadows under the two squat supports (shifted +1px right for top-left light)
    for cx in (11, 36):
        hline(img, cx - 8, cx + 9, 29, INK[1])
        hline(img, cx - 7, cx + 8, 29, INK[0])
        hline(img, cx - 6, cx + 7, 30, INK[1])
        hline(img, cx - 4, cx + 5, 30, INK[0])

    # 2. Squat bronze hourglass supports (centered at cx = 11 and cx = 36, y = 15..29)
    for cx in (11, 36):
        # Top bronze collar/capital tucked beneath seat
        px(img, cx - 6, 15, BZ[0])
        hline(img, cx - 5, cx - 2, 15, BZ[2])
        hline(img, cx - 1, cx + 3, 15, BZ[1])
        hline(img, cx + 4, cx + 5, 15, STW[0])
        px(img, cx + 6, 15, BZ[0])

        px(img, cx - 7, 16, BZ[0])
        px(img, cx - 6, 16, BZ[4])
        hline(img, cx - 5, cx - 3, 16, BZ[3])
        hline(img, cx - 2, cx + 1, 16, BZ[2])
        hline(img, cx + 2, cx + 5, 16, BZ[1])
        px(img, cx + 6, 16, STW[1])
        px(img, cx + 7, 16, BZ[0])

        # Outer squat bronze side spindles (3px wide each: outline, metallic core, outline)
        for y in range(17, 27):
            # Left spindle (cx-7 .. cx-5)
            px(img, cx - 7, y, BZ[0])
            if y in (17, 26):
                px(img, cx - 6, y, BZ[2])
            elif y in (21, 22):
                px(img, cx - 6, y, BZ[4])
            else:
                px(img, cx - 6, y, BZ[3])
            px(img, cx - 5, y, BZ[0])

            # Right spindle (cx+5 .. cx+7)
            px(img, cx + 5, y, BZ[0])
            if y in (17, 26):
                px(img, cx + 6, y, BZ[1])
            elif y in (21, 22):
                px(img, cx + 6, y, BZ[3])
            else:
                px(img, cx + 6, y, BZ[2])
            px(img, cx + 7, y, BZ[0])

        # Pinched glass bulb + bright sand wedges (center chamber cx-4 .. cx+4, y = 17..26)
        # y = 17: upper glass top
        px(img, cx - 4, 17, GL[0])
        px(img, cx - 3, 17, GL[6])
        px(img, cx - 2, 17, GL[4])
        hline(img, cx - 1, cx + 1, 17, GL[2])
        hline(img, cx + 2, cx + 3, 17, GL[1])
        px(img, cx + 4, 17, GL[0])

        # y = 18: upper glass cavity
        px(img, cx - 4, 18, GL[0])
        px(img, cx - 3, 18, GL[5])
        hline(img, cx - 2, cx + 1, 18, GL[2])
        hline(img, cx + 2, cx + 3, 18, GL[1])
        px(img, cx + 4, 18, GL[0])

        # y = 19: upper remaining sand funnel wedge (width 7: cx-3 .. cx+3)
        px(img, cx - 3, 19, GL[0])
        px(img, cx - 2, 19, CR[6])
        px(img, cx - 1, 19, CR[5])
        px(img, cx, 19, CR[3])  # funnel depression in middle
        px(img, cx + 1, 19, BZ[4])
        px(img, cx + 2, 19, BZ[3])
        px(img, cx + 3, 19, GL[0])

        # y = 20: upper sand wedge converging to pinch (width 5: cx-2 .. cx+2)
        px(img, cx - 2, 20, GL[0])
        px(img, cx - 1, 20, CR[6])
        px(img, cx, 20, BZ[5])
        px(img, cx + 1, 20, BZ[3])
        px(img, cx + 2, 20, GL[0])

        # y = 21: pinched waist (width 3: cx-1 .. cx+1) with falling bright sand grain
        px(img, cx - 1, 21, GL[0])
        px(img, cx, 21, CR[6])
        px(img, cx + 1, 21, GL[0])

        # y = 22: lower neck widening (width 5: cx-2 .. cx+2) with falling sand stream
        px(img, cx - 2, 22, GL[0])
        px(img, cx - 1, 22, GL[3])
        px(img, cx, 22, BZ[5])
        px(img, cx + 1, 22, GL[1])
        px(img, cx + 2, 22, GL[0])

        # y = 23: apex of lower bright sand wedge (width 7: cx-3 .. cx+3)
        px(img, cx - 3, 23, GL[0])
        px(img, cx - 2, 23, GL[5])
        px(img, cx - 1, 23, GL[2])
        px(img, cx, 23, CR[6])
        px(img, cx + 1, 23, CR[4])
        px(img, cx + 2, 23, GL[1])
        px(img, cx + 3, 23, GL[0])

        # y = 24: lower bright sand cone widening (width 9: cx-4 .. cx+4)
        px(img, cx - 4, 24, GL[0])
        px(img, cx - 3, 24, GL[5])
        px(img, cx - 2, 24, CR[6])
        px(img, cx - 1, 24, BZ[5])
        px(img, cx, 24, CR[5])
        px(img, cx + 1, 24, BZ[4])
        px(img, cx + 2, 24, BZ[3])
        px(img, cx + 3, 24, GL[1])
        px(img, cx + 4, 24, GL[0])

        # y = 25: wide bright sand wedge filling lower bulb
        px(img, cx - 4, 25, GL[0])
        px(img, cx - 3, 25, CR[6])
        px(img, cx - 2, 25, BZ[5])
        px(img, cx - 1, 25, CR[5])
        px(img, cx, 25, BZ[4])
        px(img, cx + 1, 25, CR[4])
        px(img, cx + 2, 25, BZ[3])
        px(img, cx + 3, 25, BZ[2])
        px(img, cx + 4, 25, GL[0])

        # y = 26: sand wedge base seated in lower bronze cup
        px(img, cx - 4, 26, GL[0])
        px(img, cx - 3, 26, CR[5])
        px(img, cx - 2, 26, CR[4])
        px(img, cx - 1, 26, BZ[4])
        px(img, cx, 26, BZ[3])
        px(img, cx + 1, 26, CR[3])
        px(img, cx + 2, 26, BZ[2])
        px(img, cx + 3, 26, BZ[1])
        px(img, cx + 4, 26, GL[0])

        # Squat bronze base (y = 27..29)
        px(img, cx - 7, 27, BZ[0])
        px(img, cx - 6, 27, BZ[4])
        px(img, cx - 5, 27, BZ[5])
        hline(img, cx - 4, cx - 2, 27, BZ[4])
        hline(img, cx - 1, cx + 2, 27, BZ[3])
        hline(img, cx + 3, cx + 5, 27, BZ[2])
        px(img, cx + 6, 27, BZ[1])
        px(img, cx + 7, 27, BZ[0])

        px(img, cx - 7, 28, BZ[0])
        hline(img, cx - 6, cx - 3, 28, BZ[3])
        hline(img, cx - 2, cx + 1, 28, BZ[2])
        hline(img, cx + 2, cx + 5, 28, BZ[1])
        px(img, cx + 6, 28, STW[0])
        px(img, cx + 7, 28, BZ[0])

        hline(img, cx - 6, cx + 6, 29, BZ[0])

    # 3. Thick black oak seat spanning across both hourglasses (x = 1..46, y = 2..14)
    # Top plane: y = 2..9 (8px tall, ~29% of sprite height), Front thick face: y = 10..14 (5px tall)
    hline(img, 3, 44, 2, K[0])

    # y = 3: top-back bevelled oak rim
    px(img, 2, 3, K[0])
    hline(img, 3, 15, 3, K[5])
    hline(img, 16, 33, 3, K[4])
    hline(img, 34, 44, 3, K[3])
    px(img, 45, 3, K[0])

    # Fill top plane base (y = 4..8, x = 1..46)
    draw.rectangle([2, 4, 45, 8], fill=K[3])
    vline(img, 1, 4, 13, K[0])
    vline(img, 46, 4, 13, K[0])
    vline(img, 2, 4, 9, K[4])   # left lit edge
    vline(img, 45, 4, 9, K[2])  # right shaded edge

    # Plank join groove along y = 6 splitting top into two heavy oak boards
    hline(img, 3, 44, 6, K[1])
    for gx in (10, 11, 26, 27, 40):
        px(img, gx, 6, K[2])
    hline(img, 3, 21, 7, K[4])  # light catch below plank seam on left half

    # Black oak wood grain & knot texture on top plane
    hline(img, 5, 12, 4, K[4])
    hline(img, 18, 23, 5, K[2])
    hline(img, 27, 34, 4, K[2])
    hline(img, 37, 43, 5, K[2])
    hline(img, 6, 13, 8, K[2])
    hline(img, 22, 29, 8, K[2])
    hline(img, 34, 42, 7, K[2])
    # Small dark oak knot near center
    px(img, 24, 4, K[2])
    px(img, 25, 4, K[1])
    px(img, 24, 5, K[1])
    px(img, 25, 5, K[2])

    # Flush bronze tenon studs over each hourglass support
    for sx in (9, 13, 34, 38):
        px(img, sx, 4, BZ[4])
        px(img, sx, 5, BZ[1])
        px(img, sx, 7, BZ[4])
        px(img, sx, 8, BZ[1])

    # y = 9: crisp front chamfer lip separating top plane from thick front face
    hline(img, 2, 17, 9, K[5])
    hline(img, 18, 35, 9, K[4])
    hline(img, 36, 45, 9, K[3])
    px(img, 22, 9, K[3])  # small age nick in front bevel

    # y = 10..13: thick vertical front face of the black oak slab
    hline(img, 2, 26, 10, K[2])
    hline(img, 27, 45, 10, K[1])
    hline(img, 4, 14, 10, K[3])
    hline(img, 18, 23, 10, K[3])

    hline(img, 2, 30, 11, K[2])
    hline(img, 31, 45, 11, K[1])
    hline(img, 7, 16, 11, K[1])
    hline(img, 25, 33, 11, K[1])

    hline(img, 2, 20, 12, K[2])
    hline(img, 21, 45, 12, K[1])
    hline(img, 3, 9, 12, K[1])
    hline(img, 14, 19, 12, K[3])

    hline(img, 2, 45, 13, K[1])
    hline(img, 4, 11, 13, K[2])
    hline(img, 35, 44, 13, K[0])

    # Age split check on front timber edge
    px(img, 22, 10, K[1])
    px(img, 22, 11, K[0])
    px(img, 23, 12, K[0])

    # Subtle bronze mounting pins on front face aligned over supports
    for bx in (8, 14, 33, 39):
        px(img, bx, 11, BZ[3])
        px(img, bx, 12, BZ[1])

    # y = 14: bottom outline of black oak seat
    hline(img, 2, 45, 14, K[0])

    return img


def draw_helmet_drip_catcher() -> Image.Image:
    """fa-helmet-drip-catcher (32x16):
    An overturned copper helmet sits wedged between two stones,
    its broad brim framing blue water and its nose guard jutting over the front.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    CU = RAMPS["orange"]
    WA = RAMPS["blue"]
    CW = RAMPS["coolwhite"]
    ST = RAMPS["pavement"]
    INK = RAMPS["ink"]

    # 1. Ground contact shadow across y = 14..15
    hline(img, 2, 30, 14, INK[1])
    hline(img, 3, 29, 14, INK[0])
    hline(img, 4, 28, 15, INK[1])
    hline(img, 9, 24, 15, INK[0])

    # 2. Left wedging stone (x = 1..9, y = 6..14) with 3/4 top facet & front rock face
    hline(img, 3, 6, 6, ST[0])
    px(img, 2, 7, ST[0])
    hline(img, 3, 5, 7, ST[5])
    hline(img, 6, 7, 7, ST[4])
    px(img, 8, 7, ST[0])

    px(img, 1, 8, ST[0])
    hline(img, 2, 4, 8, ST[5])
    hline(img, 5, 7, 8, ST[4])
    px(img, 8, 8, ST[3])
    px(img, 9, 8, ST[0])

    px(img, 1, 9, ST[0])
    hline(img, 2, 4, 9, ST[4])
    hline(img, 5, 6, 9, ST[3])
    hline(img, 7, 8, 9, ST[2])
    px(img, 9, 9, ST[0])

    for y in (10, 11, 12):
        px(img, 1, y, ST[0])
        px(img, 9, y, ST[0])
    hline(img, 2, 4, 10, ST[3])
    hline(img, 5, 7, 10, ST[2])
    px(img, 8, 10, ST[1])

    hline(img, 2, 3, 11, ST[3])
    px(img, 4, 11, ST[1])  # rock fissure
    hline(img, 5, 6, 11, ST[2])
    hline(img, 7, 8, 11, ST[1])

    hline(img, 2, 5, 12, ST[2])
    hline(img, 6, 8, 12, ST[1])

    px(img, 2, 13, ST[0])
    hline(img, 3, 7, 13, ST[1])
    hline(img, 8, 9, 13, ST[0])
    hline(img, 3, 8, 14, ST[0])

    # 3. Right wedging stone (x = 22..30, y = 6..14)
    hline(img, 25, 28, 6, ST[0])
    px(img, 24, 7, ST[0])
    hline(img, 25, 26, 7, ST[5])
    hline(img, 27, 28, 7, ST[4])
    px(img, 29, 7, ST[0])

    px(img, 22, 8, ST[0])
    hline(img, 23, 25, 8, ST[5])
    hline(img, 26, 28, 8, ST[4])
    px(img, 29, 8, ST[3])
    px(img, 30, 8, ST[0])

    px(img, 22, 9, ST[0])
    hline(img, 23, 25, 9, ST[4])
    hline(img, 26, 27, 9, ST[3])
    hline(img, 28, 29, 9, ST[2])
    px(img, 30, 9, ST[0])

    for y in (10, 11, 12):
        px(img, 22, y, ST[0])
        px(img, 30, y, ST[0])
    hline(img, 23, 25, 10, ST[2])
    hline(img, 26, 28, 10, ST[2])
    px(img, 29, 10, ST[1])
    px(img, 24, 10, ST[3])

    hline(img, 23, 25, 11, ST[2])
    px(img, 26, 11, ST[1])  # rock crack
    px(img, 27, 11, ST[2])
    hline(img, 28, 29, 11, ST[1])

    hline(img, 23, 24, 12, ST[2])
    hline(img, 25, 29, 12, ST[1])

    px(img, 22, 13, ST[0])
    hline(img, 23, 28, 13, ST[1])
    px(img, 29, 13, ST[0])
    hline(img, 23, 28, 14, ST[0])

    # 4. Inverted copper helmet dome wedged snugly between the two stones (x = 9..22, y = 8..14)
    for y in range(8, 12):
        px(img, 9, y, CU[0])
        px(img, 22, y, CU[0])

    # y = 8: shadow cast directly beneath overhanging broad brim
    px(img, 10, 8, CU[1])
    hline(img, 11, 13, 8, CU[2])
    hline(img, 14, 19, 8, CU[1])
    hline(img, 20, 21, 8, CU[0])

    # y = 9: curved copper dome catching top-left light
    px(img, 10, 9, CU[2])
    hline(img, 11, 12, 9, CU[4])
    px(img, 13, 9, CU[3])
    hline(img, 18, 19, 9, CU[2])
    hline(img, 20, 21, 9, CU[1])

    # y = 10: bright specular gleam on hammered copper cheek
    px(img, 10, 10, CU[2])
    px(img, 11, 10, CU[5])
    px(img, 12, 10, CU[4])
    px(img, 13, 10, CU[3])
    px(img, 18, 10, CU[2])
    hline(img, 19, 21, 10, CU[1])

    # y = 11: lower mid dome
    px(img, 10, 11, CU[1])
    hline(img, 11, 12, 11, CU[3])
    px(img, 13, 11, CU[2])
    px(img, 18, 11, CU[2])
    hline(img, 19, 21, 11, CU[1])

    # y = 12: curving toward bottom of overturned crown
    px(img, 10, 12, CU[0])
    hline(img, 11, 13, 12, CU[2])
    hline(img, 14, 17, 12, CU[1])
    hline(img, 18, 20, 12, CU[1])
    px(img, 21, 12, CU[0])

    # y = 13..14: base of overturned helmet dome
    px(img, 11, 13, CU[0])
    hline(img, 12, 14, 13, CU[2])
    hline(img, 15, 19, 13, CU[1])
    px(img, 20, 13, CU[0])
    hline(img, 12, 19, 14, CU[0])

    # 5. Broad copper brim (y = 1..7, x = 5..26) framing blue water basin (y = 3..5, x = 9..22)
    hline(img, 10, 21, 1, CU[0])

    # y = 2: back flat surface of broad brim
    hline(img, 7, 9, 2, CU[0])
    px(img, 10, 2, CU[4])
    hline(img, 11, 14, 2, CU[5])
    hline(img, 15, 17, 2, CU[4])
    hline(img, 18, 21, 2, CU[3])
    hline(img, 22, 24, 2, CU[0])

    # y = 3: broad side brims + shaded back meniscus of blue water
    px(img, 6, 3, CU[0])
    px(img, 7, 3, CU[5])
    px(img, 8, 3, CU[4])
    px(img, 9, 3, CU[1])  # inner copper rim lip
    hline(img, 10, 12, 3, WA[1])
    hline(img, 13, 17, 3, WA[2])
    hline(img, 18, 21, 3, WA[3])
    px(img, 22, 3, CU[2])
    hline(img, 23, 24, 3, CU[3])
    px(img, 25, 3, CU[0])

    # y = 4: widest span of broad brim (22px) + blue water with drip ripple ring
    px(img, 5, 4, CU[0])
    px(img, 6, 4, CU[5])
    px(img, 7, 4, CU[4])
    px(img, 8, 4, CU[1])
    px(img, 9, 4, WA[1])
    hline(img, 10, 11, 4, WA[2])
    px(img, 12, 4, WA[4])
    hline(img, 13, 14, 4, WA[5])
    px(img, 15, 4, CW[5])  # bright drip highlight
    hline(img, 16, 17, 4, WA[3])
    px(img, 18, 4, WA[5])
    hline(img, 19, 20, 4, WA[4])
    px(img, 21, 4, WA[3])
    px(img, 22, 4, WA[2])
    hline(img, 23, 24, 4, CU[3])
    px(img, 25, 4, CU[2])
    px(img, 26, 4, CU[0])

    # y = 5: wide side brims + lower half of blue water pool
    px(img, 5, 5, CU[0])
    px(img, 6, 5, CU[4])
    px(img, 7, 5, CU[2])  # brim rivet on left wing
    px(img, 8, 5, CU[3])
    px(img, 9, 5, CU[2])
    px(img, 10, 5, WA[2])
    hline(img, 11, 12, 5, WA[3])
    hline(img, 13, 14, 5, WA[5])
    px(img, 15, 5, WA[4])
    hline(img, 16, 17, 5, WA[5])
    hline(img, 18, 19, 5, WA[4])
    px(img, 20, 5, WA[5])
    px(img, 21, 5, WA[3])
    px(img, 22, 5, CU[3])
    px(img, 23, 5, CU[3])
    px(img, 24, 5, CU[1])  # brim rivet on right wing
    px(img, 25, 5, CU[2])
    px(img, 26, 5, CU[0])

    # y = 6: broad front brim framing the water basin
    px(img, 6, 6, CU[0])
    px(img, 7, 6, CU[4])
    hline(img, 8, 11, 6, CU[5])
    hline(img, 12, 13, 6, CU[4])
    hline(img, 18, 21, 6, CU[3])
    hline(img, 22, 24, 6, CU[2])
    px(img, 25, 6, CU[0])

    # y = 7: front lip thickness of broad brim resting over inner stone ledges
    hline(img, 7, 9, 7, CU[0])
    hline(img, 10, 12, 7, CU[2])
    hline(img, 19, 21, 7, CU[1])
    hline(img, 22, 24, 7, CU[0])

    # 6. Copper nose guard riveted at front brim (y = 6) and jutting over the front (y = 6..12)
    # Mounting plate at y = 6
    px(img, 13, 6, CU[2])
    px(img, 14, 6, CU[5])
    px(img, 15, 6, CU[1])  # central mounting rivet
    px(img, 16, 6, CU[5])
    px(img, 17, 6, CU[4])
    px(img, 18, 6, CU[1])

    # Projecting nasal bar (y = 7..10, x = 13..18 with crisp dark side outlines)
    for y in (7, 8, 9, 10):
        px(img, 13, y, CU[0])
        px(img, 18, y, CU[0])

    px(img, 14, 7, CU[5])
    px(img, 15, 7, CU[5])
    px(img, 16, 7, CU[4])
    px(img, 17, 7, CU[3])

    px(img, 14, 8, CU[5])
    px(img, 15, 8, CU[4])
    px(img, 16, 8, CU[3])
    px(img, 17, 8, CU[2])

    px(img, 14, 9, CU[5])
    px(img, 15, 9, CU[4])
    px(img, 16, 9, CU[3])
    px(img, 17, 9, CU[2])

    px(img, 14, 10, CU[4])
    px(img, 15, 10, CU[3])
    px(img, 16, 10, CU[2])
    px(img, 17, 10, CU[1])

    # Tapered nasal tip at y = 11..12 + drop shadow on dome behind/beside it
    px(img, 14, 11, CU[0])
    px(img, 15, 11, CU[4])
    px(img, 16, 11, CU[2])
    px(img, 17, 11, CU[0])
    px(img, 18, 11, CU[0])  # cast shadow to bottom-right

    hline(img, 15, 16, 12, CU[0])
    px(img, 17, 12, CU[0])

    return img


def draw_glowworm_log() -> Image.Image:
    """fa-glowworm-log (32x16):
    A short black log lies split side up, with a row of large lime-green
    hollows and a forked splinter at one end.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    K = RAMPS["kuro"]
    FG = RAMPS["foliage"]
    MS = RAMPS["moss"]
    INK = RAMPS["ink"]

    # 1. Opaque soft contact shadow beneath log belly (y = 14..15)
    hline(img, 3, 27, 14, INK[1])
    hline(img, 4, 25, 14, INK[0])
    hline(img, 5, 25, 15, INK[1])
    hline(img, 8, 22, 15, INK[0])

    # 2. Main short black log trunk (x = 1..23, y = 1..14)
    # Top outline
    hline(img, 3, 23, 1, K[0])

    # Left half-round end cap in 3/4 view (x = 1..3, y = 2..13)
    px(img, 2, 2, K[0])
    px(img, 2, 3, K[0])
    px(img, 2, 4, K[0])
    vline(img, 1, 5, 10, K[0])
    px(img, 2, 11, K[0])
    px(img, 2, 12, K[0])
    px(img, 3, 13, K[0])

    # End-grain half-circle detail at x = 2..3
    px(img, 3, 2, K[5])
    vline(img, 3, 3, 6, K[4])
    px(img, 2, 5, K[4])
    px(img, 2, 6, K[3])
    px(img, 2, 7, K[3])
    px(img, 3, 7, K[4])
    px(img, 2, 8, K[2])
    px(img, 2, 9, K[1])
    px(img, 2, 10, K[1])
    vline(img, 3, 8, 11, K[1])
    px(img, 3, 12, K[0])

    # Flat split wood top plane (x = 4..23, y = 2..7; 6px top plane above 7px curved bark face)
    hline(img, 4, 15, 2, K[5])
    hline(img, 16, 23, 2, K[4])
    for y in range(3, 7):
        hline(img, 4, 23, y, K[3])

    # Split wood grain lines across bridges & edges
    px(img, 9, 3, K[4])
    px(img, 10, 4, K[2])
    px(img, 9, 5, K[2])
    px(img, 16, 3, K[2])
    px(img, 17, 4, K[4])
    px(img, 16, 6, K[2])
    px(img, 23, 4, K[2])
    px(img, 23, 5, K[4])

    # Front split lip (y = 7) catching top-left light + subtle green glow bounce under hollows
    hline(img, 4, 16, 7, K[4])
    hline(img, 17, 23, 7, K[3])

    # Rounded rough black bark front face (x = 4..23, y = 8..13) + bottom outline (y = 14)
    hline(img, 4, 23, 8, K[1])
    for bx in (5, 6, 11, 12, 13, 19, 20):
        px(img, bx, 8, K[2])

    hline(img, 4, 23, 9, K[1])
    for bx in (4, 8, 9, 15, 16, 22):
        px(img, bx, 9, K[2])
    for bx in (7, 14, 21):
        px(img, bx, 9, K[0])

    hline(img, 4, 23, 10, K[1])
    for bx in (6, 7, 12, 13, 18):
        px(img, bx, 10, K[2])
    for bx in (10, 11, 17, 22):
        px(img, bx, 10, K[0])

    hline(img, 4, 22, 11, K[1])
    for bx in (5, 8, 9, 14, 15, 19, 20):
        px(img, bx, 11, K[0])
    px(img, 23, 11, K[1])

    hline(img, 4, 22, 12, K[0])
    for bx in (6, 7, 12, 13, 17):
        px(img, bx, 12, K[1])
    px(img, 23, 12, K[1])

    hline(img, 4, 22, 13, K[0])
    for bx in (8, 9, 15):
        px(img, bx, 13, K[1])
    px(img, 23, 13, K[0])

    hline(img, 4, 22, 14, K[0])

    # 3. Forked splinter at the right end (x = 24..30, y = 1..12) with open V-notch at y = 6..7
    # Upper jagged tine extending to x = 30
    hline(img, 24, 27, 1, K[0])

    hline(img, 24, 25, 2, K[5])
    px(img, 26, 2, K[4])
    hline(img, 27, 29, 2, K[0])

    hline(img, 24, 26, 3, K[4])
    hline(img, 27, 28, 3, K[5])
    hline(img, 29, 30, 3, K[0])  # sharp upper splinter tip

    hline(img, 24, 25, 4, K[3])
    hline(img, 26, 27, 4, K[2])
    hline(img, 28, 29, 4, K[0])

    px(img, 24, 5, K[2])
    hline(img, 25, 27, 5, K[0])

    # Inner V-crotch (x = 25..31 at y = 6 and x = 26..31 at y = 7 remain transparent!)
    px(img, 24, 6, K[0])

    px(img, 24, 7, K[3])
    px(img, 25, 7, K[0])

    # Lower jagged tine extending to x = 29 (y = 8..12)
    hline(img, 24, 25, 8, K[4])
    hline(img, 26, 28, 8, K[0])

    hline(img, 24, 26, 9, K[4])
    hline(img, 27, 28, 9, K[3])
    px(img, 29, 9, K[0])  # sharp lower splinter tip

    hline(img, 24, 26, 10, K[2])
    hline(img, 27, 28, 10, K[1])
    px(img, 29, 10, K[0])

    hline(img, 24, 25, 11, K[1])
    hline(img, 26, 28, 11, K[0])

    hline(img, 24, 25, 12, K[0])

    # 4. Row of three large lime-green hollows recessed into the split top face (y = 3..6)
    for hx in (4, 11, 18):
        # Oval bevelled wood corners
        px(img, hx, 3, K[2])
        px(img, hx + 4, 3, K[2])
        px(img, hx, 6, K[3])
        px(img, hx + 4, 6, K[2])

        # Sunken dark-green top inner wall (y = 3)
        px(img, hx + 1, 3, FG[1])
        px(img, hx + 2, 3, FG[3])
        px(img, hx + 3, 3, FG[2])

        # Upper glowing cavity (y = 4)
        px(img, hx, 4, FG[2])
        px(img, hx + 1, 4, FG[5])
        px(img, hx + 2, 4, FG[6])
        px(img, hx + 3, 4, FG[5])
        px(img, hx + 4, 4, FG[2])

        # Bright lime-green bioluminescent core (y = 5)
        px(img, hx, 5, FG[3])
        px(img, hx + 1, 5, FG[6])
        px(img, hx + 2, 5, MS[5])
        px(img, hx + 3, 5, FG[6])
        px(img, hx + 4, 5, FG[4])

        # Lower lime-green cavity floor (y = 6)
        px(img, hx + 1, 6, FG[5])
        px(img, hx + 2, 6, FG[6])
        px(img, hx + 3, 6, FG[5])

        # Faint green glow reflected onto the split wood lip right below each hollow
        px(img, hx + 2, 7, FG[3])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-guardroom-sand-timer-bench", (48, 32), draw_sand_timer_bench()),
        ("fa-helmet-drip-catcher", (32, 16), draw_helmet_drip_catcher()),
        ("fa-glowworm-log", (32, 16), draw_glowworm_log()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()