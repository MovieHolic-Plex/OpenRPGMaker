import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL: dict[str, list[tuple[int, int, int, int]]] = {}
VALID_RGB: set[tuple[int, int, int]] = set()
for ramp_name, hex_list in PALETTE_HEX.items():
    rgba_list = []
    for hx in hex_list:
        rgb = hex_to_rgb(hx)
        VALID_RGB.add(rgb)
        rgba_list.append((rgb[0], rgb[1], rgb[2], 255))
    PAL[ramp_name] = rgba_list


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def plot_row(img: Image.Image, x_start: int, y: int, colors: list[tuple[int, int, int, int] | None]) -> None:
    for i, c in enumerate(colors):
        if c is not None:
            px(img, x_start + i, y, c)


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def draw_cave_drip_pinwheel() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = PAL["ink"]
    conc = PAL["concrete"]
    pave = PAL["pavement"]
    glass = PAL["glass"]
    tile = PAL["tile"]
    white = PAL["white"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    moss = PAL["moss"]

    # 1. Soft opaque contact shadow under the stone basin
    hline(img, 6, 25, 30, ink[0])
    px(img, 5, 30, pave[0])
    px(img, 26, 30, pave[0])
    hline(img, 4, 27, 29, ink[0])
    px(img, 3, 28, pave[0])
    px(img, 28, 28, pave[0])

    # 2. Carved 3/4 top-down stone basin (x=2..29, y=18..29)
    # Back top outline
    hline(img, 6, 16, 18, conc[0])
    hline(img, 17, 25, 18, pave[0])
    px(img, 4, 19, conc[0])
    px(img, 5, 19, conc[0])
    px(img, 26, 19, pave[0])
    px(img, 27, 19, pave[0])
    px(img, 3, 20, conc[0])
    px(img, 28, 20, pave[0])

    # Left & right outer vertical outlines
    vline(img, 2, 21, 26, conc[0])
    vline(img, 29, 21, 26, pave[0])
    px(img, 3, 27, conc[0])
    px(img, 28, 27, pave[0])
    px(img, 4, 28, pave[0])
    px(img, 5, 28, pave[0])
    px(img, 26, 28, pave[0])
    px(img, 27, 28, pave[0])
    hline(img, 6, 25, 29, pave[0])

    # Top plane stone rim
    hline(img, 6, 13, 19, conc[5])
    hline(img, 14, 21, 19, conc[4])
    hline(img, 22, 25, 19, conc[3])

    px(img, 4, 20, conc[6])
    px(img, 5, 20, conc[5])
    px(img, 26, 20, conc[3])
    px(img, 27, 20, conc[2])

    for y in (21, 22, 23):
        px(img, 3, y, conc[6] if y <= 22 else conc[5])
        px(img, 4, y, conc[5])
        px(img, 27, y, conc[3])
        px(img, 28, y, conc[2])
    px(img, 5, 23, conc[5])
    px(img, 26, 23, conc[3])

    # Front top stone rim (y=24)
    hline(img, 4, 15, 24, conc[5])
    hline(img, 6, 10, 24, conc[6])
    hline(img, 16, 23, 24, conc[4])
    hline(img, 24, 27, 24, conc[3])
    px(img, 11, 24, conc[2])
    px(img, 21, 24, conc[2])

    # Basin inner back stone wall (y=20) & dark water pool (y=21..23)
    hline(img, 6, 18, 20, conc[1])
    hline(img, 19, 25, 20, pave[1])

    hline(img, 5, 11, 21, glass[1])
    hline(img, 12, 26, 21, glass[0])
    hline(img, 5, 8, 22, glass[2])
    hline(img, 9, 17, 22, glass[1])
    hline(img, 18, 26, 22, glass[0])
    hline(img, 6, 11, 23, glass[2])
    hline(img, 12, 19, 23, glass[1])
    hline(img, 20, 25, 23, glass[0])

    # Basin front vertical carved stone face (y=25..28)
    # Left cheek
    px(img, 3, 24, conc[4])
    px(img, 3, 25, conc[3])
    px(img, 3, 26, conc[2])
    for x in (4, 5):
        px(img, x, 25, conc[4])
        px(img, x, 26, conc[3])
        px(img, x, 27, conc[2])

    # Center masonry blocks
    hline(img, 6, 14, 25, conc[3])
    hline(img, 15, 21, 25, conc[2])
    hline(img, 6, 16, 26, conc[2])
    hline(img, 17, 21, 26, conc[1])
    hline(img, 6, 18, 27, conc[1])
    hline(img, 19, 21, 27, conc[0])
    hline(img, 6, 12, 28, conc[1])
    hline(img, 13, 21, 28, pave[1])

    # Right shaded cheek
    for x in range(22, 28):
        if x <= 25:
            px(img, x, 25, conc[2] if x <= 23 else conc[1])
            px(img, x, 26, conc[1])
            px(img, x, 27, pave[1])
            px(img, x, 28, conc[0])
        else:
            px(img, x, 25, conc[1])
            px(img, x, 26, pave[1])
            px(img, x, 27, conc[0])
    px(img, 28, 24, conc[2])
    px(img, 28, 25, conc[1])
    px(img, 28, 26, pave[1])

    # Masonry block joints and subtle damp cave moss
    vline(img, 11, 25, 28, pave[1])
    px(img, 12, 25, conc[4])
    px(img, 12, 26, conc[3])
    vline(img, 21, 25, 28, pave[0])
    px(img, 7, 28, moss[1])
    px(img, 8, 27, moss[2])
    px(img, 8, 28, moss[1])
    px(img, 9, 28, moss[2])

    # 3. Back-right short wooden support post (x=20..23, y=9..19) & rear axle segment
    vline(img, 20, 9, 19, dwood[0])
    vline(img, 23, 9, 19, dwood[0])
    hline(img, 20, 23, 19, dwood[0])
    px(img, 20, 9, wood[5])
    px(img, 23, 9, wood[3])
    vline(img, 21, 11, 16, wood[4])
    vline(img, 21, 17, 18, dwood[4])
    vline(img, 22, 11, 15, dwood[3])
    vline(img, 22, 16, 18, dwood[2])
    # Axle resting in rear notch
    px(img, 21, 10, wood[5])
    px(img, 22, 10, wood[3])
    px(img, 20, 10, wood[5])
    px(img, 20, 11, wood[3])
    px(img, 18, 11, wood[5])
    px(img, 19, 11, wood[5])
    px(img, 18, 12, dwood[0])
    px(img, 19, 12, dwood[0])

    # 4. Four wooden spoon paddles radiating from central hub (15, 12)
    # --- Top Spoon (x=13..20, y=1..9) ---
    for y in range(7, 10):
        px(img, 15, y, wood[0])
        px(img, 16, y, cedar[5])
        px(img, 17, y, cedar[3])
        px(img, 18, y, wood[0])
    plot_row(img, 15, 1, [cedar[0], cedar[0], cedar[0], cedar[0]])
    plot_row(img, 14, 2, [cedar[0], cedar[6], cedar[6], cedar[5], cedar[4], cedar[0]])
    plot_row(img, 13, 3, [cedar[0], cedar[6], cedar[2], cedar[1], cedar[2], cedar[3], cedar[4], wood[0]])
    plot_row(img, 13, 4, [cedar[0], cedar[5], cedar[1], cedar[1], cedar[2], cedar[3], cedar[4], wood[0]])
    plot_row(img, 13, 5, [cedar[0], cedar[5], cedar[2], cedar[2], cedar[3], cedar[4], cedar[3], wood[0]])
    plot_row(img, 14, 6, [wood[0], cedar[4], cedar[5], cedar[4], cedar[3], wood[0]])

    # --- Left Spoon (x=2..13, y=7..12) catching the falling water drop ---
    px(img, 10, 9, wood[0])
    px(img, 11, 9, wood[0])
    px(img, 12, 10, wood[0])
    px(img, 10, 10, cedar[5])
    px(img, 11, 10, cedar[5])
    px(img, 12, 11, cedar[5])
    px(img, 10, 11, cedar[3])
    px(img, 11, 11, cedar[3])
    px(img, 12, 12, cedar[3])
    px(img, 10, 12, wood[0])
    px(img, 11, 12, wood[0])

    plot_row(img, 4, 7, [cedar[0], cedar[0], cedar[0], cedar[0], cedar[0]])
    plot_row(img, 3, 8, [cedar[0], cedar[6], cedar[5], cedar[4], cedar[4], cedar[5], cedar[0]])
    plot_row(img, 2, 9, [cedar[0], cedar[6], cedar[2], glass[5], glass[6], glass[4], cedar[2], cedar[5]])
    plot_row(img, 2, 10, [cedar[0], cedar[6], cedar[5], cedar[1], cedar[2], cedar[2], cedar[5], cedar[5]])
    plot_row(img, 3, 11, [wood[0], cedar[4], cedar[5], cedar[4], cedar[3], cedar[3], cedar[3]])
    plot_row(img, 4, 12, [wood[0], wood[0], wood[0], wood[0], wood[0]])

    # --- Right Spoon (x=18..29, y=11..16) ---
    px(img, 18, 11, wood[0])
    px(img, 19, 11, wood[0])
    px(img, 20, 12, wood[0])
    px(img, 21, 12, wood[0])
    px(img, 18, 12, cedar[5])
    px(img, 19, 12, cedar[5])
    px(img, 20, 13, cedar[5])
    px(img, 21, 13, cedar[5])
    px(img, 18, 13, cedar[3])
    px(img, 19, 13, cedar[3])
    px(img, 20, 14, cedar[3])
    px(img, 21, 14, cedar[3])
    px(img, 18, 14, wood[0])
    px(img, 19, 14, wood[0])
    px(img, 20, 15, wood[0])
    px(img, 21, 15, wood[0])

    plot_row(img, 24, 11, [cedar[0], cedar[0], cedar[0], cedar[0]])
    plot_row(img, 23, 12, [cedar[0], cedar[6], cedar[6], cedar[5], cedar[4], wood[0]])
    plot_row(img, 22, 13, [cedar[5], cedar[5], cedar[2], cedar[1], cedar[2], cedar[3], cedar[4], wood[0]])
    plot_row(img, 22, 14, [cedar[3], cedar[4], cedar[1], cedar[1], cedar[2], cedar[3], cedar[3], wood[0]])
    plot_row(img, 23, 15, [wood[0], cedar[4], cedar[4], cedar[3], cedar[2], wood[0]])
    plot_row(img, 24, 16, [wood[0], wood[0], wood[0], wood[0]])

    # --- Bottom Spoon (x=12..19, y=15..23) dipping into the basin water ---
    for y in range(15, 18):
        px(img, 14, y, wood[0])
        px(img, 15, y, cedar[5])
        px(img, 16, y, cedar[3])
        px(img, 17, y, wood[0])
    plot_row(img, 13, 18, [cedar[0], cedar[5], cedar[5], cedar[4], cedar[3], wood[0]])
    plot_row(img, 12, 19, [cedar[0], cedar[6], cedar[2], cedar[1], cedar[2], cedar[3], cedar[4], wood[0]])
    plot_row(img, 12, 20, [cedar[0], cedar[5], cedar[1], cedar[1], cedar[2], cedar[3], cedar[3], wood[0]])
    plot_row(img, 12, 21, [glass[5], cedar[4], cedar[2], cedar[2], cedar[3], cedar[3], cedar[2], glass[4]])
    # Waterline ripples wrapping around the submerged spoon bowl
    plot_row(img, 10, 22, [glass[3], glass[5], glass[6], white[5], glass[5], tile[3], tile[2], glass[5], glass[6], glass[4], glass[3]])
    plot_row(img, 12, 23, [glass[3], glass[4], glass[5], glass[6], glass[5], glass[4], glass[3]])

    # 5. Central wooden wheel hub (x=13..18, y=10..14)
    plot_row(img, 14, 10, [wood[0], wood[5], wood[5], wood[0]])
    plot_row(img, 13, 11, [wood[0], wood[6], wood[5], wood[4], wood[3], wood[0]])
    plot_row(img, 13, 12, [wood[0], wood[5], wood[4], wood[3], wood[2], wood[0]])
    plot_row(img, 13, 13, [wood[0], wood[4], wood[3], wood[2], wood[1], wood[0]])
    plot_row(img, 14, 14, [wood[0], wood[1], wood[1], wood[0]])

    # 6. Front axle segment & front-left short wooden post (x=7..10, y=13..24)
    px(img, 13, 12, cedar[5])
    px(img, 12, 13, cedar[5])
    px(img, 11, 13, cedar[5])
    px(img, 13, 13, wood[3])
    px(img, 12, 14, wood[3])
    px(img, 11, 14, wood[3])
    px(img, 13, 14, dwood[0])
    px(img, 12, 15, dwood[0])
    px(img, 11, 15, dwood[0])

    vline(img, 7, 13, 24, dwood[0])
    vline(img, 10, 13, 24, dwood[0])
    hline(img, 7, 10, 24, dwood[0])
    # Top U-notch cradling front axle end-grain
    px(img, 8, 13, wood[5])
    px(img, 10, 13, wood[4])
    px(img, 8, 14, cedar[6])
    px(img, 9, 14, cedar[4])
    vline(img, 8, 15, 20, wood[4])
    vline(img, 8, 21, 23, dwood[4])
    vline(img, 9, 15, 19, dwood[3])
    vline(img, 9, 20, 23, dwood[2])

    # 7. Falling water drop & splash beads above left spoon
    px(img, 6, 1, glass[3])
    px(img, 6, 2, glass[5])
    px(img, 7, 2, glass[2])
    plot_row(img, 5, 3, [glass[3], white[6], glass[5], glass[1]])
    plot_row(img, 5, 4, [glass[2], glass[6], glass[4], glass[1]])
    plot_row(img, 5, 5, [glass[1], glass[4], glass[3], glass[1]])
    px(img, 6, 6, glass[1])
    px(img, 7, 6, glass[1])
    # Tiny splash beads kicking off the spoon bowl
    px(img, 3, 6, glass[5])
    px(img, 9, 6, glass[6])

    return img


def draw_mushroom_cap_shield() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = PAL["ink"]
    steel = PAL["steel"]
    asph = PAL["asphalt"]
    kaw = PAL["kawara"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    cream = PAL["cream"]
    soil = PAL["soil"]
    moss = PAL["moss"]

    # 1. Soft opaque ground contact shadow under grounded shield rim & mushroom bases
    hline(img, 4, 11, 22, ink[0])
    hline(img, 3, 13, 23, ink[0])
    hline(img, 4, 14, 24, soil[0])
    hline(img, 6, 13, 25, soil[1])
    px(img, 3, 22, moss[1])
    px(img, 4, 23, moss[2])
    px(img, 5, 24, moss[1])
    px(img, 12, 25, soil[2])

    hline(img, 14, 28, 27, soil[0])
    hline(img, 13, 29, 28, ink[0])
    hline(img, 14, 29, 29, ink[0])
    hline(img, 15, 28, 30, soil[0])
    px(img, 28, 27, moss[2])
    px(img, 29, 27, moss[1])

    # 2. Dark concave underside pocket of the lifted right shield rim
    for y in range(7, 17):
        for x in range(17, 25):
            dx = x - 14.2
            dy = y - 12.2
            if (dx / 10.2) ** 2 + (dy / 6.2) ** 2 <= 1.0:
                if x >= 23 or y >= 15:
                    px(img, x, y, steel[0])
                else:
                    px(img, x, y, asph[0])

    # 3. Cluster of 3 plump white mushrooms growing underneath the lifted right side
    # --- Mushroom A: Large hero mushroom (x=19..28, y=12..28) ---
    for y in range(19, 28):
        px(img, 21, y, white[0])
        px(img, 22, y, white[3] if y == 19 else white[5])
        px(img, 23, y, white[2] if y == 19 else white[4])
        px(img, 24, y, white[1] if y <= 20 else white[2])
        px(img, 25, y, white[0])
    px(img, 20, 26, white[0])
    px(img, 21, 26, white[5])
    px(img, 20, 27, white[0])
    px(img, 21, 27, white[4])
    hline(img, 21, 24, 28, white[0])

    hline(img, 21, 25, 12, white[0])
    plot_row(img, 20, 13, [white[0], white[2], white[2], white[2], white[3], white[3], white[3], white[0]])
    plot_row(img, 19, 14, [white[0], white[5], white[6], white[6], white[5], white[5], white[4], white[3], white[2], white[0]])
    plot_row(img, 19, 15, [white[0], white[6], white[6], white[6], white[5], white[4], white[5], white[3], white[2], white[0]])
    plot_row(img, 19, 16, [white[0], white[5], white[6], white[5], white[5], white[4], white[3], white[3], white[1], white[0]])
    plot_row(img, 19, 17, [white[0], white[4], white[5], white[4], white[4], white[3], white[2], white[2], white[1], white[0]])
    plot_row(img, 20, 18, [cream[0], cream[2], cream[2], cream[1], cream[1], cream[1], cream[0], cream[0]])

    # --- Mushroom B: Medium front-left mushroom (x=13..21, y=18..29) ---
    for y in range(24, 29):
        px(img, 15, y, white[0])
        px(img, 16, y, white[3] if y == 24 else white[5])
        px(img, 17, y, white[2] if y == 24 else white[4])
        px(img, 18, y, white[1] if y == 24 else white[2])
        px(img, 19, y, white[0])
    hline(img, 16, 18, 29, white[0])

    hline(img, 15, 19, 18, white[0])
    plot_row(img, 14, 19, [white[0], white[2], white[2], white[2], white[3], white[2], white[0]])
    plot_row(img, 13, 20, [white[0], white[5], white[6], white[6], white[5], white[5], white[4], white[2], white[0]])
    plot_row(img, 13, 21, [white[0], white[6], white[6], white[5], white[5], white[4], white[3], white[2], white[0]])
    plot_row(img, 13, 22, [white[0], white[4], white[5], white[4], white[4], white[3], white[2], white[1], white[0]])
    plot_row(img, 14, 23, [cream[0], cream[2], cream[2], cream[1], cream[1], cream[0], cream[0]])

    # --- Mushroom C: Small button mushroom on lower right (x=24..30, y=21..29) ---
    for y in range(26, 29):
        px(img, 26, y, white[0])
        px(img, 27, y, white[3] if y == 26 else white[5])
        px(img, 28, y, white[2])
        px(img, 29, y, white[0])
    hline(img, 27, 28, 29, white[0])

    hline(img, 26, 28, 21, white[0])
    plot_row(img, 25, 22, [white[0], white[6], white[6], white[4], white[0]])
    plot_row(img, 24, 23, [white[0], white[6], white[6], white[5], white[4], white[2], white[0]])
    plot_row(img, 24, 24, [white[0], white[4], white[5], white[4], white[3], white[1], white[0]])
    plot_row(img, 25, 25, [cream[0], cream[2], cream[1], cream[1], cream[0]])

    # 4. Tilted round iron shield resting on left ground and pushed up on right
    cx, cy = 12.5, 11.0
    theta = math.radians(-28.0)
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)
    a, b = 10.8, 6.8

    def ellipse_r(x: float, y: float) -> float:
        dx = x - cx
        dy = y - cy
        u = dx * cos_t + dy * sin_t
        v = -dx * sin_t + dy * cos_t
        return math.sqrt((u / a) ** 2 + (v / b) ** 2)

    in_top: set[tuple[int, int]] = set()
    for y in range(32):
        for x in range(32):
            if ellipse_r(x, y) <= 1.0:
                in_top.add((x, y))

    # Add 2px front rim thickness along the lower-left / front curve
    in_edge: set[tuple[int, int]] = set()
    for y in range(1, 32):
        for x in range(32):
            if (x, y) in in_top:
                continue
            if x <= 16 and ((x, y - 1) in in_top or (x, y - 2) in in_top):
                in_edge.add((x, y))
            elif 17 <= x <= 20 and (x, y - 1) in in_top:
                in_edge.add((x, y))

    shield_mask = in_top | in_edge

    for x, y in shield_mask:
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in shield_mask:
                is_outline = True
                break
        if is_outline:
            px(img, x, y, steel[0])
            continue

        if (x, y) in in_edge:
            px(img, x, y, steel[2] if x <= 11 else steel[1])
            continue

        r = ellipse_r(x, y)
        dx = x - cx
        dy = y - cy
        light = -(dx * 0.72 + dy * 0.72)

        if r >= 0.74:
            # Rolled outer steel rim
            if light > 4.5:
                col = steel[6]
            elif light > 1.0:
                col = steel[5]
            elif light > -2.5:
                col = steel[4]
            else:
                col = steel[3]
        elif r >= 0.66:
            # Indented inner rim groove
            col = steel[1] if light > -2.0 else steel[0]
        else:
            # Tempered dark-iron inner field with diagonal metallic sheen
            sheen = abs((dx + dy) + 1.5) <= 1.3
            if light > 3.5:
                col = steel[4] if sheen else kaw[4]
            elif light > 0.5:
                col = kaw[4] if sheen else kaw[3]
            elif light > -3.0:
                col = kaw[3] if sheen else kaw[2]
            else:
                col = kaw[2] if sheen else kaw[1]
        px(img, x, y, col)

    # Battle scratch detail on the lower-left iron plate
    for sx, sy in ((7, 14), (8, 13), (9, 12)):
        px(img, sx, sy, steel[0])
        px(img, sx, sy + 1, steel[5])

    # 8 steel rim rivets around the shield perimeter
    for k in range(8):
        ang = k * (math.pi / 4.0) + 0.2
        u = 0.56 * a * math.cos(ang)
        v = 0.56 * b * math.sin(ang)
        rx = round(cx + u * cos_t - v * sin_t)
        ry = round(cy + u * sin_t + v * cos_t)
        light = -((rx - cx) + (ry - cy))
        px(img, rx, ry, steel[6] if light > 1.5 else steel[5])
        if (rx + 1, ry + 1) in in_top and ellipse_r(rx + 1, ry + 1) < 0.65:
            px(img, rx + 1, ry + 1, steel[1])

    # Raised hemispherical central iron boss / umbo (x=9..15, y=8..12)
    hline(img, 10, 14, 8, steel[0])
    hline(img, 10, 14, 12, steel[0])
    vline(img, 9, 9, 11, steel[0])
    vline(img, 15, 9, 11, steel[0])
    hline(img, 11, 14, 13, kaw[0])
    px(img, 15, 12, kaw[0])

    plot_row(img, 11, 8, [steel[5], steel[5], steel[4]])
    plot_row(img, 10, 9, [steel[5], cwhite[5], steel[6], steel[4], steel[3]])
    plot_row(img, 10, 10, [steel[4], steel[6], steel[5], steel[3], steel[2]])
    plot_row(img, 10, 11, [steel[2], steel[3], steel[2], steel[1], steel[1]])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-cave-drip-pinwheel": draw_cave_drip_pinwheel(),
        "fa-mushroom-cap-shield": draw_mushroom_cap_shield(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, expected_size=(32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()