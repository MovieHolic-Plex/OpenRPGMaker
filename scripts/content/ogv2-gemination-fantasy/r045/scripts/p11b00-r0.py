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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def rect_fill(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_turmeric_cut_root() -> Image.Image:
    """32x16 3/4 top-down wooden cutting board with a single knobbly turmeric root
    lying flat beside three cut round orange slices."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    W = PAL["wood"]
    CD = PAL["cedar"]
    DW = PAL["darkwood"]
    CH = PAL["cha"]
    OR = PAL["orange"]
    YL = PAL["yellow"]

    # 1. Soft opaque contact shadow under cutting board and handle
    hline(img, 5, 29, 15, DW[0])
    put(img, 4, 14, DW[0])
    put(img, 29, 14, DW[0])
    vline(img, 30, 6, 14, DW[0])
    hline(img, 2, 3, 12, DW[0])

    # 2. Wooden cutting board (3/4 top-down: wide top plane y=4..11, front face y=12..13)
    # Top plane base fill
    rect_fill(img, 4, 4, 28, 11, CD[4])
    hline(img, 4, 24, 4, CD[5])
    vline(img, 4, 4, 10, CD[5])
    rect_fill(img, 23, 8, 28, 10, CD[3])

    # Subtle wood grain streaks on board top
    hline(img, 6, 13, 6, CD[5])
    hline(img, 16, 23, 5, CD[5])
    hline(img, 8, 15, 9, CD[3])
    hline(img, 19, 26, 7, CD[3])

    # Front-top edge bevel highlight of board (y=11)
    hline(img, 4, 15, 11, CD[5])
    hline(img, 16, 24, 11, CD[4])
    hline(img, 25, 28, 11, CD[3])

    # Front vertical thickness face of board (y=12..13)
    hline(img, 4, 11, 12, W[4])
    hline(img, 12, 21, 12, W[3])
    hline(img, 22, 28, 12, W[2])
    hline(img, 4, 10, 13, W[3])
    hline(img, 11, 20, 13, W[2])
    hline(img, 21, 28, 13, W[1])

    # Board outer outlines in darkest wood ramp shade
    hline(img, 4, 28, 3, W[0])
    hline(img, 5, 28, 14, W[0])
    vline(img, 3, 4, 5, W[0])
    vline(img, 3, 11, 13, W[0])
    vline(img, 29, 4, 13, W[0])

    # Left cutting-board handle (3/4 top plane y=6..8 + front thickness y=9..10)
    hline(img, 2, 3, 5, W[0])
    vline(img, 1, 6, 10, W[0])
    hline(img, 2, 3, 11, W[0])
    put(img, 2, 6, CD[5])
    put(img, 3, 6, CD[5])
    put(img, 2, 7, CD[5])
    put(img, 3, 7, CD[4])
    put(img, 2, 8, CD[4])
    put(img, 3, 8, CD[4])
    put(img, 2, 9, W[4])
    put(img, 3, 9, W[4])
    put(img, 2, 10, W[2])
    put(img, 3, 10, W[3])

    # Cast shadows of root and slices onto board top surface
    hline(img, 6, 16, 10, CD[2])
    hline(img, 6, 9, 9, CD[2])
    hline(img, 21, 25, 8, CD[2])
    hline(img, 19, 22, 11, CD[3])
    hline(img, 24, 28, 11, CD[2])

    # 3. Single knobbly turmeric root (x=4..17, y=1..9) - horizontal bulbous rhizome, NO fingers
    # Left tapered tail (x=4..6)
    vline(img, 4, 4, 6, CH[0])

    put(img, 5, 3, CH[0])
    put(img, 5, 4, CH[5])
    put(img, 5, 5, CH[4])
    put(img, 5, 6, CH[3])
    put(img, 5, 7, CH[0])

    put(img, 6, 2, CH[0])
    put(img, 6, 3, CH[6])
    put(img, 6, 4, CH[5])
    put(img, 6, 5, CH[4])
    put(img, 6, 6, CH[3])
    put(img, 6, 7, CH[2])
    put(img, 6, 8, CH[0])

    # Knobbly upper-left swell & first transverse papery growth ring (x=7..9)
    put(img, 7, 1, CH[0])
    put(img, 7, 2, YL[4])
    put(img, 7, 3, CH[4])
    put(img, 7, 4, CH[3])
    put(img, 7, 5, CH[3])
    put(img, 7, 6, CH[2])
    put(img, 7, 7, CH[2])
    put(img, 7, 8, CH[0])

    put(img, 8, 1, CH[0])
    put(img, 8, 2, YL[4])
    put(img, 8, 3, CH[6])
    put(img, 8, 4, YL[3])
    put(img, 8, 5, CH[5])
    put(img, 8, 6, CH[4])
    put(img, 8, 7, CH[2])
    put(img, 8, 8, CH[0])

    put(img, 9, 2, CH[0])
    put(img, 9, 3, CH[6])
    put(img, 9, 4, CH[5])
    put(img, 9, 5, CH[4])
    put(img, 9, 6, CH[4])
    put(img, 9, 7, CH[2])
    put(img, 9, 8, CH[0])

    # Central waist & second transverse ridge across ochre skin (x=10..12)
    put(img, 10, 2, CH[0])
    put(img, 10, 3, CH[4])
    put(img, 10, 4, CH[3])
    put(img, 10, 5, CH[3])
    put(img, 10, 6, CH[2])
    put(img, 10, 7, CH[2])
    put(img, 10, 8, CH[1])
    put(img, 10, 9, CH[0])

    put(img, 11, 2, CH[0])
    put(img, 11, 3, CH[6])
    put(img, 11, 4, YL[3])
    put(img, 11, 5, CH[5])
    put(img, 11, 6, CH[4])
    put(img, 11, 7, CH[3])
    put(img, 11, 8, CH[2])
    put(img, 11, 9, CH[0])

    put(img, 12, 2, CH[0])
    put(img, 12, 3, CH[6])
    put(img, 12, 4, CH[5])
    put(img, 12, 5, CH[5])
    put(img, 12, 6, CH[4])
    put(img, 12, 7, CH[3])
    put(img, 12, 8, CH[2])
    put(img, 12, 9, CH[0])

    # Skin collar right behind the oblique cut face (x=13)
    put(img, 13, 2, CH[0])
    put(img, 13, 3, CH[4])
    put(img, 13, 4, CH[3])
    put(img, 13, 5, CH[3])
    put(img, 13, 6, CH[2])
    put(img, 13, 7, CH[2])
    put(img, 13, 8, CH[1])
    put(img, 13, 9, CH[0])

    # Bright glowing orange cut cross-section on the right end of root (x=14..17, y=2..9)
    put(img, 14, 2, CH[0])
    put(img, 14, 3, OR[4])
    put(img, 14, 4, OR[5])
    put(img, 14, 5, OR[5])
    put(img, 14, 6, OR[4])
    put(img, 14, 7, OR[3])
    put(img, 14, 8, OR[2])
    put(img, 14, 9, CH[0])

    put(img, 15, 2, CH[0])
    put(img, 15, 3, OR[4])
    put(img, 15, 4, YL[4])
    put(img, 15, 5, OR[5])
    put(img, 15, 6, OR[4])
    put(img, 15, 7, OR[3])
    put(img, 15, 8, OR[2])
    put(img, 15, 9, OR[0])

    put(img, 16, 3, OR[0])
    put(img, 16, 4, OR[4])
    put(img, 16, 5, OR[4])
    put(img, 16, 6, OR[3])
    put(img, 16, 7, OR[2])
    put(img, 16, 8, OR[0])

    vline(img, 17, 4, 7, OR[0])

    # 4. Three cut round turmeric slices lying on right half of board (3/4 oval faces + skin rim)
    # Slice 1 (back-right, x=20..25, y=4..7)
    for x, c in zip(range(21, 25), [CH[1], CH[3], CH[2], CH[1]]):
        put(img, x, 4, c)
    for x, c in zip(range(20, 26), [CH[1], OR[4], OR[5], OR[4], OR[3], CH[0]]):
        put(img, x, 5, c)
    for x, c in zip(range(20, 26), [CH[0], OR[3], YL[4], OR[3], OR[2], CH[0]]):
        put(img, x, 6, c)
    hline(img, 21, 24, 7, CH[0])

    # Slice 2 (front-right, slightly overlapping Slice 1 corner, x=23..28, y=6..10)
    for x, c in zip(range(24, 28), [CH[1], CH[3], CH[2], CH[1]]):
        put(img, x, 6, c)
    for x, c in zip(range(23, 29), [CH[1], OR[4], OR[5], OR[4], OR[3], CH[0]]):
        put(img, x, 7, c)
    for x, c in zip(range(23, 29), [CH[1], OR[4], YL[4], OR[4], OR[2], CH[0]]):
        put(img, x, 8, c)
    for x, c in zip(range(23, 28), [CH[0], OR[3], OR[3], OR[2], CH[1]]):
        put(img, x, 9, c)
    hline(img, 24, 27, 10, CH[0])

    # Slice 3 (front-middle, beside root's cut end, x=18..22, y=7..10)
    for x, c in zip(range(19, 22), [CH[2], CH[3], CH[1]]):
        put(img, x, 7, c)
    for x, c in zip(range(18, 23), [CH[1], OR[4], OR[5], OR[4], CH[0]]):
        put(img, x, 8, c)
    for x, c in zip(range(18, 23), [CH[0], OR[3], OR[4], OR[2], CH[0]]):
        put(img, x, 9, c)
    hline(img, 19, 21, 10, CH[0])

    return img


def draw_apothecary_twist_packets() -> Image.Image:
    """32x16 3/4 top-down small wooden tray holding four rectangular paper herb
    packets tied with string, with a green herb sprig peeking out of one."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    W = PAL["wood"]
    DW = PAL["darkwood"]
    CR = PAL["cream"]
    CH = PAL["cha"]
    ST = PAL["straw"]
    FL = PAL["foliage"]

    # 1. Soft opaque contact shadow under the wooden tray
    hline(img, 2, 29, 15, DW[0])
    put(img, 1, 14, DW[0])
    put(img, 29, 14, DW[0])
    vline(img, 30, 7, 14, DW[0])

    # 2. Small wooden tray (x=1..29, y=4..14) cradling the lower half of the 4 packets
    # Back corners & side walls in 3/4 view
    hline(img, 1, 3, 4, W[0])
    hline(img, 27, 29, 4, W[0])
    vline(img, 1, 5, 13, W[0])
    vline(img, 29, 5, 13, W[0])

    # Lit top surfaces of left and right wooden tray rims
    vline(img, 2, 5, 7, W[6])
    vline(img, 2, 8, 10, W[5])
    vline(img, 28, 5, 7, W[5])
    vline(img, 28, 8, 10, W[4])

    # Dark tray recess behind/around packets
    rect_fill(img, 3, 5, 27, 10, W[1])

    # 3. Four rectangular cream paper herb packets inside tray (x=3..27, y=2..10)
    # Packet interiors: P1=4..8 (cx=6), P2=10..14 (cx=12), P3=16..20 (cx=18), P4=22..26 (cx=24)
    packet_starts = [4, 10, 16, 22]

    # Vertical dark paper outlines separating and bounding the 4 rectangular bundles
    for bx in [3, 9, 15, 21, 27]:
        vline(img, bx, 3, 10, CR[0])

    for idx, x0 in enumerate(packet_starts):
        cx = x0 + 2
        # Crisp rectangular top outline per packet (with 1px gap at dividers so all 4 count cleanly)
        hline(img, x0, x0 + 4, 2, CR[0])

        # 3/4 Top plane of the rectangular folded paper bundle (y=3..4)
        row3 = [CR[6], CR[6], ST[3], CR[5], CR[4]]
        row4 = [CR[6], CR[5], ST[2], CR[5], CR[4]]
        for dx in range(5):
            put(img, x0 + dx, 3, row3[dx])
            put(img, x0 + dx, 4, row4[dx])

        # Front face of rectangular paper bundle (y=5..10) shaded top-left to bottom-right
        row5 = [CR[5], CR[5], CH[3], CR[4], CR[3]]
        row6 = [CR[5], CR[4], CH[3], CR[4], CR[3]]
        # Horizontal string tied snugly across the rectangular bundle at y=7 + knot highlight
        row7 = [CH[3], CH[4], ST[4], CH[3], CH[2]]
        row8 = [CR[5], CR[4], CH[3], CR[3], CR[2]]
        row9 = [CR[4], CR[4], CH[2], CR[3], CR[2]]
        row10 = [CR[3], CR[3], CH[1], CR[2], CR[1]]

        for dx in range(5):
            put(img, x0 + dx, 5, row5[dx])
            put(img, x0 + dx, 6, row6[dx])
            put(img, x0 + dx, 7, row7[dx])
            put(img, x0 + dx, 8, row8[dx])
            put(img, x0 + dx, 9, row9[dx])
            put(img, x0 + dx, 10, row10[dx])

        # Tiny 1px twine knot shadow/tail detail right below the center knot
        put(img, cx + 1, 8, CH[2] if idx % 2 == 0 else CR[2])

    # 4. Green herb sprig peeking out of Packet 2 (x0=10..14, cx=12, y=0..4)
    # Slight tucked paper opening at top of Packet 2 where the sprig emerges
    put(img, 11, 4, CR[2])
    put(img, 12, 4, FL[2])
    put(img, 13, 4, CR[2])

    # Sprig dark foliage[0] outline
    put(img, 10, 0, FL[0])
    put(img, 11, 0, FL[0])
    put(img, 13, 0, FL[0])
    put(img, 14, 0, FL[0])
    put(img, 9, 1, FL[0])
    put(img, 12, 1, FL[0])
    put(img, 15, 1, FL[0])
    put(img, 9, 2, FL[0])
    put(img, 15, 2, FL[0])
    put(img, 10, 3, FL[0])
    put(img, 14, 3, FL[0])

    # Sprig lit green leaves and central stem
    put(img, 10, 1, FL[6])
    put(img, 11, 1, FL[5])
    put(img, 10, 2, FL[4])
    put(img, 11, 2, FL[5])
    put(img, 11, 3, FL[3])
    put(img, 12, 2, FL[3])
    put(img, 12, 3, FL[4])
    put(img, 13, 1, FL[5])
    put(img, 14, 1, FL[4])
    put(img, 13, 2, FL[4])
    put(img, 14, 2, FL[3])
    put(img, 13, 3, FL[2])

    # 5. Wooden tray front rim lip (y=11), 3D front panel (y=12..13), and bottom outline (y=14)
    hline(img, 2, 14, 11, W[6])
    hline(img, 15, 24, 11, W[5])
    hline(img, 25, 28, 11, W[4])

    # Tray front face with subtle wood grain and corner joinery shading
    hline(img, 2, 12, 12, W[4])
    hline(img, 13, 22, 12, W[3])
    hline(img, 23, 28, 12, W[2])
    put(img, 3, 12, W[2])
    put(img, 27, 12, W[1])
    hline(img, 6, 11, 12, W[5])

    hline(img, 2, 11, 13, W[3])
    hline(img, 12, 21, 13, W[2])
    hline(img, 22, 28, 13, W[1])
    hline(img, 15, 19, 13, W[3])

    hline(img, 2, 28, 14, W[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-turmeric-cut-root", (32, 16), draw_turmeric_cut_root()),
        ("fa-apothecary-twist-packets", (32, 16), draw_apothecary_twist_packets()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(out_dir / f"{sprite_id}.png", format="PNG")


if __name__ == "__main__":
    main()