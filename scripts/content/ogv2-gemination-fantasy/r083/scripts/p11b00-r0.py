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


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_hammerhead_log_split_bin() -> Image.Image:
    """48x32 3/4 top-down open two-compartment wooden firewood & kindling bin
    with big forged black-iron hammerhead end posts and short stout base."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    DW = PAL["darkwood"]
    FW = PAL["floorwood"]
    CD = PAL["cedar"]
    CR = PAL["cream"]
    ST = PAL["straw"]
    KR = PAL["kuro"]
    AS = PAL["asphalt"]

    # 1. Soft opaque ground contact shadow under posts, feet, and box base
    hspan(img, 5, 43, 28, AS[1])
    hspan(img, 4, 44, 29, AS[0])
    hspan(img, 5, 14, 30, AS[1])
    hspan(img, 19, 29, 30, AS[0])
    hspan(img, 34, 44, 30, AS[1])
    px(img, 45, 29, AS[1])

    # 2. Base feet & short wide central handle-collar base plinth (y=26..28)
    # Left wooden skid foot under box
    rect(img, 10, 26, 13, 27, W[0])
    hspan(img, 11, 12, 26, W[3])
    # Right wooden skid foot under box
    rect(img, 34, 26, 37, 27, W[0])
    hspan(img, 35, 36, 26, W[2])
    # Short stout central handle-base plinth (x=19..28, y=26..28)
    rect(img, 19, 26, 28, 28, KR[0])
    hspan(img, 20, 22, 26, KR[4])
    hspan(img, 23, 25, 26, W[4])
    hspan(img, 26, 27, 26, KR[2])
    hspan(img, 20, 22, 27, KR[3])
    hspan(img, 23, 24, 27, W[3])
    px(img, 25, 27, W[2])
    hspan(img, 26, 27, 27, KR[1])

    # 3. Open two-compartment wooden box back rim & dark interior cavity (x=9..38, y=4..15)
    hspan(img, 9, 38, 4, W[0])
    hspan(img, 9, 23, 5, W[6])
    hspan(img, 24, 38, 5, W[5])
    hspan(img, 9, 23, 6, W[2])
    hspan(img, 24, 38, 6, W[1])
    rect(img, 9, 7, 38, 14, DW[0])
    # Inner side walls of compartments
    for y in range(6, 15):
        px(img, 9, y, W[4])
        px(img, 38, y, W[2])

    # 4. Left compartment contents: chunky split firewood logs (x=10..22, y=3..14)
    # Log 1: Back-left split log peeking over back rim (x=10..14, y=3..8)
    hspan(img, 11, 13, 3, DW[0])
    px(img, 10, 4, DW[0])
    hspan(img, 11, 12, 4, DW[2])
    px(img, 13, 4, CD[5])
    px(img, 14, 4, DW[0])
    for y in range(5, 8):
        px(img, 10, y, DW[1])
        px(img, 11, y, W[2])
        px(img, 12, y, CD[5])
        px(img, 13, y, CR[4])
        px(img, 14, y, DW[0])
    hspan(img, 11, 13, 7, CR[5])
    px(img, 12, 6, CD[3])  # split grain fleck
    hspan(img, 11, 13, 8, DW[0])

    # Log 2: Back-center split log with upward flat heartwood face (x=14..18, y=3..8)
    hspan(img, 15, 17, 3, DW[0])
    px(img, 14, 4, DW[0])
    px(img, 15, 4, CR[5])
    px(img, 16, 4, CR[4])
    px(img, 17, 4, CD[5])
    px(img, 18, 4, DW[0])
    for y in range(5, 8):
        px(img, 14, y, DW[1])
        px(img, 15, y, CR[4])
        px(img, 16, y, CD[6])
        px(img, 17, y, CD[4])
        px(img, 18, y, DW[2])
    px(img, 16, 6, CD[3])
    hspan(img, 15, 17, 8, CD[5])

    # Log 3: Back-right split wedge log next to divider (x=19..22, y=4..9)
    hspan(img, 19, 21, 4, DW[0])
    for y in range(5, 8):
        px(img, 19, y, CD[5])
        px(img, 20, y, CD[6])
        px(img, 21, y, W[3])
        px(img, 22, y, DW[1])
    hspan(img, 19, 21, 8, CR[4])
    px(img, 20, 8, CR[5])
    hspan(img, 19, 22, 9, DW[0])

    # Log 4: Front-left chunky split log showing triangular front cut end (x=10..13, y=8..14)
    hspan(img, 10, 13, 8, DW[0])
    for y in range(9, 12):
        px(img, 10, y, DW[2])
        px(img, 11, y, W[3])
        px(img, 12, y, CD[6])
        px(img, 13, y, CD[4])
    # Bright split front wedge face resting at rim
    px(img, 10, 12, W[2])
    hspan(img, 11, 13, 12, CR[5])
    px(img, 10, 13, CD[5])
    px(img, 11, 13, CD[3])  # heartwood pith
    hspan(img, 12, 13, 13, CR[4])
    hspan(img, 10, 12, 14, CD[6])
    px(img, 13, 14, DW[1])

    # Log 5: Front-center split log (x=14..18, y=9..14)
    hspan(img, 14, 17, 9, DW[0])
    for y in range(10, 13):
        px(img, 14, y, DW[0])
        px(img, 15, y, CR[4])
        px(img, 16, y, CD[6])
        px(img, 17, y, CD[5])
        px(img, 18, y, DW[1])
    hspan(img, 15, 17, 13, CR[5])
    px(img, 16, 13, CD[4])
    hspan(img, 15, 17, 14, CD[5])
    px(img, 14, 14, DW[1])

    # Log 6: Front-right bark-up split log against divider (x=18..22, y=9..14)
    for y in range(10, 12):
        px(img, 18, y, DW[0])
        px(img, 19, y, W[4])
        px(img, 20, y, W[3])
        px(img, 21, y, DW[2])
        px(img, 22, y, DW[1])
    hspan(img, 19, 21, 12, CR[5])
    px(img, 22, 12, CD[4])
    px(img, 19, 13, CR[4])
    px(img, 20, 13, CD[5])
    px(img, 21, 13, CR[5])
    px(img, 22, 13, DW[2])
    hspan(img, 19, 21, 14, CD[4])
    px(img, 22, 14, DW[0])

    # 5. Center wooden divider plank separating logs & kindling (x=23..24, y=4..15)
    hspan(img, 23, 24, 4, W[0])
    for y in range(5, 15):
        px(img, 23, y, W[6] if y < 10 else W[5])
        px(img, 24, y, W[3])
        px(img, 25, y, DW[0])  # cast shadow onto kindling side

    # 6. Right compartment contents: slender bundled kindling sticks (x=25..37, y=4..14)
    kindling_cols = [
        (26, 4, [ST[4], ST[5], ST[3], FW[5], ST[4], ST[3], ST[5], CR[5], ST[4], ST[5], CR[5]]),
        (27, 5, [DW[0], DW[1], ST[2], ST[3], DW[1], ST[2], DW[0], ST[3], DW[1], ST[4]]),
        (28, 4, [FW[5], ST[4], ST[5], ST[4], FW[4], ST[5], ST[4], FW[5], ST[3], CR[5], ST[5]]),
        (29, 5, [ST[2], DW[1], ST[3], DW[0], ST[4], ST[3], DW[1], ST[2], ST[4], FW[5]]),
        (30, 3, [DW[0], ST[5], ST[4], FW[5], ST[3], ST[5], FW[4], ST[4], ST[5], CR[4], CR[5], ST[4]]),
        (31, 5, [DW[1], ST[2], DW[0], ST[4], ST[5], DW[1], ST[3], DW[0], ST[4], ST[5]]),
        (32, 4, [ST[4], FW[5], ST[5], ST[3], ST[4], FW[5], ST[5], ST[3], FW[4], CR[5], ST[4]]),
        (33, 5, [DW[0], ST[3], DW[1], FW[4], DW[0], ST[2], DW[1], ST[4], DW[0], FW[5]]),
        (34, 4, [ST[5], ST[4], FW[4], ST[5], ST[3], ST[4], FW[5], ST[3], ST[5], CR[4], CR[5]]),
        (35, 5, [DW[1], ST[2], ST[3], DW[0], ST[4], DW[1], ST[2], DW[0], ST[3], ST[4]]),
        (36, 4, [CD[5], ST[4], ST[3], FW[4], ST[5], ST[3], CD[5], ST[4], FW[4], CR[5], ST[3]]),
        (37, 6, [DW[0], ST[2], DW[1], ST[3], DW[1], ST[2], DW[0], ST[3], DW[1]]),
    ]
    for kx, ky0, shades in kindling_cols:
        for i, col in enumerate(shades):
            if ky0 + i <= 14:
                px(img, kx, ky0 + i, col)
    # Small diagonal cross-twigs & cord tie detail across kindling bundle
    px(img, 27, 8, ST[5])
    px(img, 28, 8, CR[4])
    px(img, 29, 9, ST[5])
    px(img, 30, 9, FW[5])
    px(img, 31, 10, ST[5])
    px(img, 33, 7, CR[4])
    px(img, 34, 8, ST[5])
    px(img, 35, 8, FW[5])

    # 7. Front wooden plank wall of the two-compartment box (x=9..38, y=15..25)
    # Front top rim plane
    hspan(img, 9, 23, 15, W[6])
    hspan(img, 24, 38, 15, W[5])
    # Slight log/kindling overhang accents on rim back edge
    px(img, 11, 15, CR[4])
    px(img, 16, 15, CD[5])
    px(img, 30, 15, ST[5])
    px(img, 34, 15, CR[4])
    # Overhang lip shadow
    hspan(img, 9, 23, 16, W[2])
    hspan(img, 24, 38, 16, W[1])

    # Three sturdy horizontal wooden planks (y=17..19, 20..22, 23..25)
    # Plank 1 (y=17..19)
    hspan(img, 9, 22, 17, W[5])
    hspan(img, 25, 38, 17, W[4])
    hspan(img, 9, 22, 18, W[4])
    hspan(img, 25, 38, 18, W[3])
    px(img, 13, 18, W[5])
    px(img, 18, 18, W[3])
    px(img, 29, 18, W[4])
    px(img, 34, 18, W[2])
    hspan(img, 9, 38, 19, W[0])

    # Plank 2 (y=20..22)
    hspan(img, 9, 22, 20, W[4])
    hspan(img, 25, 38, 20, W[3])
    hspan(img, 9, 22, 21, W[3])
    hspan(img, 25, 38, 21, W[2])
    px(img, 11, 21, W[4])
    px(img, 16, 20, W[5])
    px(img, 20, 21, W[2])
    px(img, 28, 20, W[4])
    px(img, 33, 21, W[1])
    hspan(img, 9, 38, 22, W[0])

    # Plank 3 / bottom sill beam (y=23..25)
    hspan(img, 9, 22, 23, W[4])
    hspan(img, 25, 38, 23, W[3])
    hspan(img, 9, 22, 24, W[2])
    hspan(img, 25, 38, 24, W[1])
    hspan(img, 9, 38, 25, W[0])

    # Center vertical divider post mortised into front wall + forged iron brackets
    for y in range(16, 25):
        px(img, 23, y, W[5] if y < 21 else W[4])
        px(img, 24, y, W[3] if y < 21 else W[2])
        px(img, 25, y, W[1])
    # Center iron T-straps
    rect(img, 22, 16, 25, 17, KR[1])
    px(img, 23, 16, KR[5])
    px(img, 24, 16, KR[3])
    rect(img, 22, 23, 25, 24, KR[1])
    px(img, 23, 23, KR[4])
    px(img, 24, 23, KR[2])

    # Iron corner straps bolting wooden box to hammer-handle end posts
    for sy in (17, 23):
        # Left strap
        px(img, 9, sy, KR[4])
        px(img, 10, sy, KR[5])
        px(img, 11, sy, KR[2])
        hspan(img, 9, 11, sy + 1, KR[1])
        # Right strap
        px(img, 36, sy, KR[3])
        px(img, 37, sy, KR[4])
        px(img, 38, sy, KR[1])
        hspan(img, 36, 38, sy + 1, KR[0])

    # 8. Vertical wooden hammer-handle end posts (Left x=5..8, Right x=39..42, y=15..28)
    for y in range(15, 26):
        # Left wooden post
        px(img, 5, y, W[0])
        px(img, 6, y, FW[5] if y < 21 else FW[4])
        px(img, 7, y, W[4] if y < 22 else W[3])
        px(img, 8, y, W[1])
        # Right wooden post
        px(img, 39, y, W[0])
        px(img, 40, y, FW[4] if y < 21 else W[4])
        px(img, 41, y, W[3] if y < 22 else W[2])
        px(img, 42, y, W[0])
    # Iron collar rings directly under the hammer heads (y=15) & iron foot ferrules (y=26..28)
    px(img, 5, 15, KR[0])
    px(img, 6, 15, KR[5])
    px(img, 7, 15, KR[3])
    px(img, 8, 15, KR[1])
    rect(img, 5, 26, 8, 28, KR[0])
    px(img, 6, 26, KR[5])
    px(img, 7, 26, KR[3])
    px(img, 6, 27, KR[3])
    px(img, 7, 27, KR[2])

    px(img, 39, 15, KR[0])
    px(img, 40, 15, KR[4])
    px(img, 41, 15, KR[2])
    px(img, 42, 15, KR[0])
    rect(img, 39, 26, 42, 28, KR[0])
    px(img, 40, 26, KR[4])
    px(img, 41, 26, KR[2])
    px(img, 40, 27, KR[2])
    px(img, 41, 27, KR[1])

    # 9. BIG FORGED BLACK-IRON HAMMER HEAD END POSTS (y=4..14)
    # --- LEFT HAMMER HEAD (x=1..10, y=4..14) ---
    # Broad outer striking poll (x=1..3, y=4..14, chamfered outer corners)
    hspan(img, 2, 3, 4, KR[0])
    hspan(img, 2, 3, 14, KR[0])
    for y in range(5, 14):
        px(img, 1, y, KR[0])
    # Top plane & bright bevel of left striking poll
    px(img, 2, 5, KR[6])
    px(img, 3, 5, KR[5])
    px(img, 2, 6, KR[5])
    px(img, 3, 6, KR[4])
    px(img, 2, 7, KR[6])
    px(img, 3, 7, KR[5])
    # Front face of left striking poll
    for y in range(8, 13):
        px(img, 2, y, KR[3] if y < 11 else KR[2])
        px(img, 3, y, KR[2] if y < 12 else KR[1])
    hspan(img, 2, 3, 13, KR[1])

    # Pinched hammer neck (x=4, y=6..12 -> crisp 2px notch top & bottom!)
    px(img, 4, 6, KR[0])
    px(img, 4, 7, KR[4])
    px(img, 4, 8, KR[5])
    px(img, 4, 9, KR[3])
    px(img, 4, 10, KR[2])
    px(img, 4, 11, KR[1])
    px(img, 4, 12, KR[0])

    # Central eye block over left post (x=5..8, y=4..14)
    hspan(img, 5, 8, 4, KR[0])
    hspan(img, 5, 8, 14, KR[0])
    # Top plane of eye block with wooden handle end & steel wedge visible in eye socket!
    px(img, 5, 5, KR[5])
    px(img, 6, 5, FW[5])
    px(img, 7, 5, KR[6])  # iron wedge driven into wood handle eye
    px(img, 8, 5, KR[4])
    px(img, 5, 6, KR[5])
    px(img, 6, 6, FW[4])
    px(img, 7, 6, W[4])
    px(img, 8, 6, KR[4])
    hspan(img, 5, 7, 7, KR[6])
    px(img, 8, 7, KR[5])
    # Front forged cheek of eye block
    for y in range(8, 13):
        px(img, 5, y, KR[4] if y < 11 else KR[3])
        px(img, 6, y, KR[3] if y < 11 else KR[2])
        px(img, 7, y, KR[2])
        px(img, 8, y, KR[1])
    hspan(img, 5, 8, 13, KR[1])

    # Inner tapered cross-peen gripping upper-left corner of wooden box (x=9..10, y=5..13)
    px(img, 9, 5, KR[0])
    px(img, 9, 6, KR[4])
    px(img, 10, 6, KR[0])
    px(img, 9, 7, KR[5])
    px(img, 10, 7, KR[4])
    for y in range(8, 12):
        px(img, 9, y, KR[2] if y < 10 else KR[1])
        px(img, 10, y, KR[1] if y < 10 else KR[0])
    px(img, 9, 12, KR[1])
    px(img, 10, 12, KR[0])
    px(img, 9, 13, KR[0])

    # --- RIGHT HAMMER HEAD (x=37..46, y=4..14, top-left lit!) ---
    # Inner tapered cross-peen gripping upper-right corner of wooden box (x=37..38, y=5..13)
    px(img, 38, 5, KR[0])
    px(img, 37, 6, KR[0])
    px(img, 38, 6, KR[5])
    px(img, 37, 7, KR[5])
    px(img, 38, 7, KR[5])
    for y in range(8, 12):
        px(img, 37, y, KR[3] if y < 10 else KR[0])
        px(img, 38, y, KR[3] if y < 10 else KR[2])
    px(img, 37, 12, KR[0])
    px(img, 38, 12, KR[1])
    px(img, 38, 13, KR[0])

    # Central eye block over right post (x=39..42, y=4..14)
    hspan(img, 39, 42, 4, KR[0])
    hspan(img, 39, 42, 14, KR[0])
    # Top plane with wooden handle end & iron wedge in eye socket
    px(img, 39, 5, KR[5])
    px(img, 40, 5, FW[5])
    px(img, 41, 5, KR[5])
    px(img, 42, 5, KR[3])
    px(img, 39, 6, KR[4])
    px(img, 40, 6, FW[4])
    px(img, 41, 6, W[3])
    px(img, 42, 6, KR[3])
    hspan(img, 39, 41, 7, KR[5])
    px(img, 42, 7, KR[4])
    # Front forged cheek of right eye block
    for y in range(8, 13):
        px(img, 39, y, KR[3])
        px(img, 40, y, KR[2])
        px(img, 41, y, KR[2] if y < 10 else KR[1])
        px(img, 42, y, KR[1])
    hspan(img, 39, 42, 13, KR[1])

    # Pinched hammer neck (x=43, y=6..12 -> crisp 2px notch top & bottom!)
    px(img, 43, 6, KR[0])
    px(img, 43, 7, KR[4])
    px(img, 43, 8, KR[4])
    px(img, 43, 9, KR[2])
    px(img, 43, 10, KR[2])
    px(img, 43, 11, KR[1])
    px(img, 43, 12, KR[0])

    # Broad outer striking poll (x=44..46, y=4..14, chamfered outer corners)
    hspan(img, 44, 45, 4, KR[0])
    hspan(img, 44, 45, 14, KR[0])
    for y in range(5, 14):
        px(img, 46, y, KR[0])
    px(img, 44, 5, KR[5])
    px(img, 45, 5, KR[4])
    px(img, 44, 6, KR[4])
    px(img, 45, 6, KR[3])
    px(img, 44, 7, KR[5])
    px(img, 45, 7, KR[4])
    for y in range(8, 13):
        px(img, 44, y, KR[2])
        px(img, 45, y, KR[1])
    hspan(img, 44, 45, 13, KR[1])

    return img


def draw_stone_grain_scoop_chair() -> Image.Image:
    """32x32 3/4 top-down grey granite chair carved like a deep curved grain scoop,
    with wide cutaway front, upward-lit concave seat pan, short squared scoop handle
    forming the upper backrest, and solid stone base on two chiseled feet."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    IB = PAL["ibushi"]
    CN = PAL["concrete"]
    PV = PAL["pavement"]
    AS = PAL["asphalt"]

    # 1. Ground contact shadow (y=28..30)
    px(img, 27, 28, AS[1])
    px(img, 27, 29, AS[0])
    hspan(img, 13, 18, 29, AS[0])
    hspan(img, 6, 13, 30, AS[0])
    hspan(img, 14, 18, 30, PV[0])
    hspan(img, 19, 27, 30, AS[0])

    # 2. Short squared stone scoop handle rising behind/forming upper backrest (x=12..19, y=1..6)
    hspan(img, 13, 18, 1, IB[0])
    # Top plane of handle
    px(img, 12, 2, IB[0])
    hspan(img, 13, 16, 2, IB[7])
    hspan(img, 17, 18, 2, IB[6])
    px(img, 19, 2, IB[0])
    # Front-top bevel of handle
    px(img, 12, 3, IB[0])
    hspan(img, 13, 15, 3, IB[7])
    hspan(img, 16, 17, 3, IB[6])
    px(img, 18, 3, IB[5])
    px(img, 19, 3, IB[0])
    # Chiseled front face & neck of scoop handle joining backrest crest
    px(img, 12, 4, IB[0])
    hspan(img, 13, 14, 4, IB[5])
    hspan(img, 15, 16, 4, IB[4])
    px(img, 17, 4, IB[3])
    px(img, 18, 4, IB[2])
    px(img, 19, 4, IB[0])

    px(img, 12, 5, IB[0])
    px(img, 13, 5, IB[5])
    hspan(img, 14, 15, 5, IB[4])
    hspan(img, 16, 17, 5, IB[3])
    px(img, 18, 5, IB[2])
    px(img, 19, 5, IB[0])

    # 3. Curved granite scoop backrest rim, sloping cutaway armrests & deep concave seat bowl
    # y=6: Back rim sweeps out to left and right from handle base
    hspan(img, 8, 11, 6, IB[0])
    px(img, 12, 6, IB[5])
    hspan(img, 13, 15, 6, IB[6])
    hspan(img, 16, 17, 6, IB[5])
    px(img, 18, 6, IB[4])
    px(img, 19, 6, IB[3])
    hspan(img, 20, 23, 6, IB[0])

    # y=7: Broad curved top plane of back scoop rim
    hspan(img, 6, 7, 7, IB[0])
    hspan(img, 8, 13, 7, IB[7])
    hspan(img, 14, 19, 7, IB[6])
    hspan(img, 20, 23, 7, IB[5])
    hspan(img, 24, 25, 7, IB[0])

    # y=8: Inner drop of hollow curved scoop backrest begins
    px(img, 5, 8, IB[0])
    hspan(img, 6, 9, 8, IB[7])
    hspan(img, 10, 11, 8, IB[6])
    hspan(img, 12, 16, 8, IB[1])
    hspan(img, 17, 19, 8, IB[2])
    hspan(img, 20, 21, 8, IB[5])
    hspan(img, 22, 25, 8, IB[5])
    px(img, 26, 8, IB[0])

    # y=9: Hollow inner curved backrest (shaded inner-left, top-left lit inner-right!)
    px(img, 4, 9, IB[0])
    hspan(img, 5, 7, 9, IB[7])
    px(img, 8, 9, IB[6])
    hspan(img, 9, 12, 9, IB[2])
    hspan(img, 13, 16, 9, IB[3])
    hspan(img, 17, 22, 9, IB[4])
    px(img, 23, 9, IB[6])
    hspan(img, 24, 26, 9, IB[5])
    px(img, 27, 9, IB[0])

    # y=10
    px(img, 4, 10, IB[0])
    hspan(img, 5, 7, 10, IB[7])
    px(img, 8, 10, IB[6])
    hspan(img, 9, 11, 10, IB[2])
    hspan(img, 12, 15, 10, IB[3])
    hspan(img, 16, 19, 10, IB[4])
    hspan(img, 20, 22, 10, IB[5])
    px(img, 23, 10, IB[6])
    hspan(img, 24, 25, 10, IB[5])
    px(img, 26, 10, IB[3])
    px(img, 27, 10, IB[0])

    # y=11: Wide curved scoop side walls (armrests) sloping forward & downward
    px(img, 3, 11, IB[0])
    px(img, 4, 11, IB[6])
    hspan(img, 5, 7, 11, IB[7])
    px(img, 8, 11, IB[2])
    hspan(img, 9, 11, 11, IB[2])
    hspan(img, 12, 15, 11, IB[3])
    hspan(img, 16, 19, 11, IB[4])
    hspan(img, 20, 22, 11, IB[5])
    hspan(img, 23, 24, 11, IB[6])
    px(img, 25, 11, IB[5])
    hspan(img, 26, 27, 11, IB[2])
    px(img, 28, 11, IB[0])

    # y=12
    px(img, 3, 12, IB[0])
    px(img, 4, 12, IB[5])
    hspan(img, 5, 7, 12, IB[7])
    hspan(img, 8, 10, 12, IB[2])
    hspan(img, 11, 14, 12, IB[3])
    hspan(img, 15, 18, 12, IB[4])
    hspan(img, 19, 22, 12, IB[5])
    hspan(img, 23, 25, 12, IB[5])
    hspan(img, 26, 27, 12, IB[2])
    px(img, 28, 12, IB[0])

    # y=13: Backrest-to-seat concave transition curve begins at sides
    px(img, 3, 13, IB[0])
    hspan(img, 4, 5, 13, IB[5])
    hspan(img, 6, 7, 13, IB[7])
    hspan(img, 8, 11, 13, IB[2])
    hspan(img, 12, 15, 13, IB[3])
    hspan(img, 16, 19, 13, IB[4])
    hspan(img, 20, 22, 13, IB[4])
    hspan(img, 23, 24, 13, IB[6])
    hspan(img, 25, 26, 13, IB[2])
    px(img, 27, 13, IB[1])
    px(img, 28, 13, IB[0])

    # y=14: Center backrest-to-seat crease + upward-facing dished seat pan emerges
    px(img, 3, 14, IB[0])
    hspan(img, 4, 5, 14, IB[5])
    hspan(img, 6, 7, 14, IB[7])
    hspan(img, 8, 9, 14, IB[3])
    hspan(img, 10, 15, 14, IB[2])  # curved seat-back crease
    hspan(img, 16, 20, 14, IB[3])  # curved seat-back crease
    hspan(img, 21, 22, 14, IB[5])
    hspan(img, 23, 24, 14, IB[5])
    hspan(img, 25, 26, 14, IB[2])
    px(img, 27, 14, IB[1])
    px(img, 28, 14, IB[0])

    # y=15: Broad upward-facing scooped stone seat pan catches top-left sky light!
    px(img, 3, 15, IB[0])
    hspan(img, 4, 5, 15, IB[5])
    px(img, 6, 15, IB[4])
    px(img, 7, 15, IB[7])  # cutaway left scoop side bevel
    hspan(img, 8, 9, 15, IB[3])
    hspan(img, 10, 12, 15, IB[4])
    hspan(img, 13, 17, 15, IB[5])
    hspan(img, 18, 22, 15, IB[6])
    px(img, 23, 15, IB[6])  # cutaway right scoop side bevel
    hspan(img, 24, 25, 15, IB[3])
    hspan(img, 26, 27, 15, IB[1])
    px(img, 28, 15, IB[0])

    # y=16: Wide open concave seat bowl
    px(img, 3, 16, IB[0])
    hspan(img, 4, 5, 16, IB[5])
    px(img, 6, 16, IB[4])
    px(img, 7, 16, IB[7])
    px(img, 8, 16, IB[3])
    hspan(img, 9, 11, 16, IB[4])
    hspan(img, 12, 16, 16, IB[5])
    hspan(img, 17, 22, 16, IB[6])
    px(img, 23, 16, IB[5])
    hspan(img, 24, 25, 16, IB[2])
    hspan(img, 26, 27, 16, IB[1])
    px(img, 28, 16, IB[0])

    # y=17: Cutaway scoop sides curve down smoothly into front of seat
    px(img, 4, 17, IB[0])
    hspan(img, 5, 6, 17, IB[4])
    hspan(img, 7, 8, 17, IB[7])
    hspan(img, 9, 10, 17, IB[4])
    hspan(img, 11, 15, 17, IB[5])
    hspan(img, 16, 21, 17, IB[6])
    hspan(img, 22, 23, 17, IB[5])
    hspan(img, 24, 25, 17, IB[2])
    px(img, 26, 17, IB[1])
    px(img, 27, 17, IB[0])

    # y=18: Wide bright scooped seat front
    px(img, 4, 18, IB[0])
    hspan(img, 5, 6, 18, IB[4])
    px(img, 7, 18, IB[3])
    hspan(img, 8, 9, 18, IB[7])
    hspan(img, 10, 13, 18, IB[5])
    hspan(img, 14, 20, 18, IB[6])
    hspan(img, 21, 22, 18, IB[6])
    hspan(img, 23, 24, 18, IB[2])
    hspan(img, 25, 26, 18, IB[1])
    px(img, 27, 18, IB[0])

    # y=19: Low cutaway front lip curving inward
    px(img, 4, 19, IB[0])
    hspan(img, 5, 6, 19, IB[4])
    hspan(img, 7, 8, 19, IB[3])
    hspan(img, 9, 11, 19, IB[7])
    hspan(img, 12, 19, 19, IB[6])
    hspan(img, 20, 21, 19, IB[6])
    hspan(img, 22, 24, 19, IB[2])
    hspan(img, 25, 26, 19, IB[1])
    px(img, 27, 19, IB[0])

    # y=20: Crisp chiseled front cutaway seat lip highlight
    px(img, 5, 20, IB[0])
    hspan(img, 6, 7, 20, IB[4])
    hspan(img, 8, 10, 20, IB[4])
    hspan(img, 11, 17, 20, IB[7])
    hspan(img, 18, 20, 20, IB[6])
    hspan(img, 21, 23, 20, IB[2])
    hspan(img, 24, 25, 20, IB[1])
    px(img, 26, 20, IB[0])

    # y=21: Front vertical thickness of stone scoop seat lip
    px(img, 5, 21, IB[0])
    hspan(img, 6, 8, 21, IB[4])
    hspan(img, 9, 13, 21, IB[5])
    hspan(img, 14, 18, 21, IB[4])
    hspan(img, 19, 22, 21, IB[3])
    hspan(img, 23, 25, 21, IB[1])
    px(img, 26, 21, IB[0])

    # y=22: Rounded lower belly of granite scoop bowl
    px(img, 6, 22, IB[0])
    hspan(img, 7, 9, 22, IB[3])
    hspan(img, 10, 15, 22, IB[4])
    hspan(img, 16, 20, 22, IB[3])
    hspan(img, 21, 23, 22, IB[2])
    px(img, 24, 22, IB[1])
    px(img, 25, 22, IB[0])

    # y=23: Deep recessed shadow crease between scoop bowl and solid stone base
    px(img, 7, 23, IB[0])
    hspan(img, 8, 11, 23, IB[2])
    hspan(img, 12, 23, 23, IB[1])
    px(img, 24, 23, IB[0])

    # 4. Solid carved stone base flaring into two broad chiseled feet (y=24..29)
    # y=24: Solid stone plinth collar
    px(img, 6, 24, IB[0])
    hspan(img, 7, 11, 24, IB[4])
    hspan(img, 12, 17, 24, IB[3])
    hspan(img, 18, 22, 24, IB[2])
    hspan(img, 23, 24, 24, IB[1])
    px(img, 25, 24, IB[0])

    # y=25: Chiseled top bevels of left & right feet + solid recessed center stone apron
    px(img, 5, 25, IB[0])
    hspan(img, 6, 11, 25, IB[6])
    px(img, 12, 25, IB[3])
    hspan(img, 13, 18, 25, IB[2])
    px(img, 19, 25, IB[2])
    hspan(img, 20, 25, 25, IB[5])
    px(img, 26, 25, IB[0])

    # y=26: Front faces of two chiseled feet united by solid stone base
    px(img, 5, 26, IB[0])
    hspan(img, 6, 8, 26, IB[5])
    hspan(img, 9, 10, 26, IB[4])
    px(img, 11, 26, IB[3])
    px(img, 12, 26, IB[1])
    hspan(img, 13, 18, 26, IB[2])
    px(img, 19, 26, IB[1])
    hspan(img, 20, 22, 26, IB[3])
    hspan(img, 23, 24, 26, IB[2])
    px(img, 25, 26, IB[1])
    px(img, 26, 26, IB[0])

    # y=27
    px(img, 5, 27, IB[0])
    hspan(img, 6, 8, 27, IB[5])
    hspan(img, 9, 10, 27, IB[4])
    px(img, 11, 27, IB[2])
    px(img, 12, 27, IB[0])
    hspan(img, 13, 18, 27, IB[1])
    px(img, 19, 27, IB[0])
    hspan(img, 20, 22, 27, IB[3])
    hspan(img, 23, 24, 27, IB[2])
    px(img, 25, 27, IB[1])
    px(img, 26, 27, IB[0])

    # y=28: Bottom outline of recessed solid center base, chiseled feet extend 1px lower
    px(img, 5, 28, IB[0])
    hspan(img, 6, 8, 28, IB[4])
    hspan(img, 9, 10, 28, IB[3])
    px(img, 11, 28, IB[2])
    hspan(img, 12, 19, 28, IB[0])
    hspan(img, 20, 22, 28, IB[2])
    hspan(img, 23, 25, 28, IB[1])
    px(img, 26, 28, IB[0])

    # y=29: Bottom outlines of the two broad chiseled feet
    hspan(img, 5, 12, 29, IB[0])
    hspan(img, 19, 26, 29, IB[0])

    # 5. Subtle asymmetrical granite mineral flecks & chisel highlights (zero face-like symmetry)
    px(img, 5, 13, CN[5])
    px(img, 9, 21, CN[6])
    px(img, 15, 17, CN[6])
    px(img, 19, 16, IB[7])
    px(img, 21, 11, CN[5])
    px(img, 13, 11, PV[2])
    px(img, 18, 18, CN[4])
    px(img, 7, 26, CN[6])
    px(img, 22, 26, PV[2])
    px(img, 25, 15, PV[1])

    return img


def main() -> None:
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hammerhead-log-split-bin", (48, 32), draw_hammerhead_log_split_bin()),
        ("fa-stone-grain-scoop-chair", (32, 32), draw_stone_grain_scoop_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()