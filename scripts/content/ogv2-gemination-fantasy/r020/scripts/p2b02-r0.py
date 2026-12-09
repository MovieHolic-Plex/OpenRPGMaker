import os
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


ALLOWED_RGB = {hex_to_rgb(hx) for shades in PALETTE.values() for hx in shades}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def px(d: ImageDraw.ImageDraw, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    d.point((x, y), fill=c)


def hline(d: ImageDraw.ImageDraw, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    d.line([(x0, y), (x1, y)], fill=c)


def vline(d: ImageDraw.ImageDraw, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    d.line([(x, y0), (x, y1)], fill=c)


def rect(
    d: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int] | None = None,
) -> None:
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def draw_pitch_nodule() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Opaque contact shadow beneath squat resin lump
    hline(d, 3, 13, 14, col("ink", 1))
    hline(d, 5, 11, 14, col("ink", 0))
    px(d, 2, 13, col("ink", 1))
    px(d, 13, 13, col("ink", 0))
    px(d, 14, 13, col("ink", 1))
    px(d, 14, 12, col("ink", 1))

    # Honey-colored pine resin silhouette outlined in yellow[0]
    hline(d, 5, 10, 1, col("yellow", 0))
    hline(d, 3, 12, 2, col("yellow", 0))
    hline(d, 2, 13, 3, col("yellow", 0))
    rect(d, 1, 4, 14, 11, col("yellow", 0))
    hline(d, 2, 13, 12, col("yellow", 0))
    hline(d, 3, 12, 13, col("yellow", 0))

    # Rounded top crown (y=2..5) with top-left glossy honey highlights
    hline(d, 5, 7, 2, col("yellow", 4))
    hline(d, 8, 9, 2, col("yellow", 3))
    px(d, 10, 2, col("yellow", 2))

    px(d, 3, 3, col("yellow", 3))
    hline(d, 4, 6, 3, col("yellow", 5))
    hline(d, 7, 9, 3, col("yellow", 4))
    hline(d, 10, 11, 3, col("yellow", 3))
    px(d, 12, 3, col("yellow", 2))

    px(d, 2, 4, col("yellow", 3))
    hline(d, 3, 5, 4, col("yellow", 5))
    hline(d, 6, 8, 4, col("yellow", 4))
    hline(d, 9, 11, 4, col("orange", 4))
    px(d, 12, 4, col("yellow", 2))
    px(d, 13, 4, col("yellow", 1))

    px(d, 2, 5, col("yellow", 3))
    hline(d, 3, 7, 5, col("yellow", 4))
    hline(d, 8, 10, 5, col("orange", 4))
    hline(d, 11, 12, 5, col("orange", 3))
    px(d, 13, 5, col("yellow", 1))

    # Squat front face (y=6..12) with warm amber subsurface glow
    px(d, 2, 6, col("yellow", 3))
    hline(d, 3, 7, 6, col("yellow", 4))
    hline(d, 8, 10, 6, col("orange", 3))
    hline(d, 11, 12, 6, col("yellow", 2))
    px(d, 13, 6, col("yellow", 1))

    rect(d, 2, 7, 13, 10, col("orange", 3))
    px(d, 2, 7, col("yellow", 3))
    px(d, 3, 7, col("yellow", 4))
    px(d, 2, 8, col("orange", 4))
    vline(d, 2, 9, 10, col("yellow", 2))
    vline(d, 12, 7, 10, col("yellow", 2))
    vline(d, 13, 7, 10, col("yellow", 1))

    px(d, 2, 11, col("yellow", 2))
    hline(d, 3, 4, 11, col("yellow", 3))
    hline(d, 5, 8, 11, col("orange", 4))
    hline(d, 9, 10, 11, col("orange", 3))
    hline(d, 11, 12, 11, col("yellow", 2))
    px(d, 13, 11, col("yellow", 1))

    hline(d, 3, 4, 12, col("yellow", 2))
    hline(d, 5, 8, 12, col("orange", 3))
    hline(d, 9, 10, 12, col("yellow", 2))
    hline(d, 11, 12, 12, col("yellow", 1))

    # Dark strip of bark embedded across the flat front (y=7..10, x=3..12)
    hline(d, 4, 11, 7, col("darkwood", 0))
    rect(d, 3, 8, 12, 9, col("darkwood", 0))
    hline(d, 4, 11, 10, col("darkwood", 0))

    px(d, 4, 8, col("darkwood", 4))
    px(d, 5, 8, col("darkwood", 5))
    px(d, 6, 8, col("darkwood", 2))
    px(d, 7, 8, col("darkwood", 4))
    px(d, 9, 8, col("darkwood", 3))
    px(d, 10, 8, col("darkwood", 1))
    px(d, 11, 8, col("darkwood", 3))

    px(d, 4, 9, col("darkwood", 3))
    px(d, 5, 9, col("darkwood", 2))
    px(d, 6, 9, col("darkwood", 4))
    px(d, 7, 9, col("darkwood", 3))
    px(d, 8, 9, col("darkwood", 1))
    px(d, 9, 9, col("darkwood", 4))
    px(d, 10, 9, col("darkwood", 2))
    px(d, 11, 9, col("darkwood", 1))
    px(d, 6, 10, col("darkwood", 1))

    # Small sticky resin bead bulging over top edge of the embedded bark
    px(d, 8, 7, col("yellow", 4))
    px(d, 8, 8, col("orange", 4))

    return img


def draw_blotting_paper_stack() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Opaque contact shadow beneath slate slab
    hline(d, 3, 28, 15, col("ink", 1))
    hline(d, 6, 26, 15, col("ink", 0))
    px(d, 2, 14, col("ink", 1))
    px(d, 29, 14, col("ink", 0))
    px(d, 30, 14, col("ink", 1))
    px(d, 30, 13, col("ink", 1))

    # Rectangular 3/4 slate slab base outlined in kawara[0]
    hline(d, 3, 27, 4, col("kawara", 0))
    hline(d, 2, 28, 5, col("kawara", 0))
    rect(d, 1, 6, 29, 13, col("kawara", 0))
    hline(d, 2, 28, 14, col("kawara", 0))

    # Slate top plane (y=5..10)
    hline(d, 3, 27, 5, col("kawara", 4))
    rect(d, 2, 6, 28, 10, col("kawara", 3))
    rect(d, 2, 6, 6, 10, col("kawara", 4))
    px(d, 3, 5, col("kawara", 5))
    vline(d, 2, 6, 8, col("kawara", 5))
    rect(d, 24, 6, 28, 10, col("kawara", 2))
    px(d, 27, 5, col("kawara", 2))
    vline(d, 28, 6, 10, col("kawara", 1))
    px(d, 3, 9, col("kawara", 2))
    px(d, 4, 10, col("kawara", 2))

    # Slate chiseled front bevel (y=11) and layered front face (y=12..13)
    hline(d, 2, 11, 11, col("kawara", 5))
    px(d, 12, 11, col("kawara", 6))
    px(d, 13, 11, col("kawara", 2))
    hline(d, 14, 22, 11, col("kawara", 4))
    hline(d, 23, 28, 11, col("kawara", 3))

    hline(d, 2, 9, 12, col("kawara", 3))
    hline(d, 10, 13, 12, col("kawara", 2))
    hline(d, 14, 21, 12, col("kawara", 3))
    hline(d, 22, 25, 12, col("kawara", 2))
    hline(d, 26, 28, 12, col("kawara", 1))

    hline(d, 2, 7, 13, col("kawara", 2))
    hline(d, 8, 15, 13, col("kawara", 1))
    hline(d, 16, 20, 13, col("kawara", 2))
    hline(d, 21, 28, 13, col("kawara", 1))

    # Lower right-offset blotting sheet group (x=5..27, y=3..10)
    hline(d, 24, 26, 3, col("cream", 0))
    rect(d, 5, 4, 27, 10, col("cream", 0))
    rect(d, 24, 4, 26, 7, col("cream", 4))
    vline(d, 26, 5, 8, col("cream", 3))
    hline(d, 25, 26, 8, col("cream", 3))

    hline(d, 6, 7, 9, col("cream", 4))
    hline(d, 8, 10, 9, col("cream", 2))
    hline(d, 11, 17, 9, col("cream", 4))
    hline(d, 18, 21, 9, col("cream", 0))
    hline(d, 22, 25, 9, col("cream", 3))
    px(d, 26, 9, col("cream", 2))

    # Middle left-offset blotting sheet group (x=3..24, y=3..8)
    px(d, 4, 3, col("cream", 0))
    vline(d, 3, 4, 8, col("cream", 0))
    px(d, 4, 9, col("cream", 0))
    vline(d, 4, 4, 7, col("cream", 5))
    vline(d, 24, 7, 8, col("cream", 0))

    # Buckled front layers across y=7..8
    hline(d, 4, 6, 8, col("cream", 5))
    hline(d, 7, 10, 8, col("cream", 4))
    hline(d, 11, 13, 8, col("cream", 1))
    hline(d, 14, 17, 8, col("cream", 4))
    hline(d, 18, 21, 8, col("cream", 5))
    hline(d, 22, 23, 8, col("cream", 2))

    hline(d, 4, 5, 7, col("cream", 3))
    hline(d, 6, 7, 7, col("cream", 1))
    hline(d, 8, 10, 7, col("cream", 0))
    hline(d, 11, 13, 7, col("cream", 5))
    hline(d, 14, 17, 7, col("cream", 0))
    hline(d, 18, 20, 7, col("cream", 2))
    hline(d, 21, 22, 7, col("cream", 4))
    px(d, 23, 7, col("cream", 0))

    # Top ivory blotting sheet (x=5..25, y=1..6)
    hline(d, 6, 23, 1, col("cream", 0))
    vline(d, 5, 2, 6, col("cream", 0))
    vline(d, 24, 2, 3, col("cream", 0))
    vline(d, 25, 4, 6, col("cream", 0))

    rect(d, 6, 2, 23, 3, col("cream", 5))
    rect(d, 6, 4, 24, 5, col("cream", 5))
    rect(d, 6, 2, 12, 5, col("cream", 6))
    px(d, 8, 3, col("cream", 5))
    px(d, 7, 4, col("cream", 5))
    hline(d, 22, 24, 4, col("cream", 4))
    hline(d, 22, 24, 5, col("cream", 4))

    # Wavy buckled front lip of top sheet (y=6)
    hline(d, 6, 7, 6, col("cream", 5))
    px(d, 8, 6, col("cream", 6))
    px(d, 9, 6, col("cream", 0))
    hline(d, 10, 13, 6, col("cream", 5))
    px(d, 14, 6, col("cream", 4))
    hline(d, 15, 16, 6, col("cream", 0))
    px(d, 17, 6, col("cream", 4))
    hline(d, 18, 21, 6, col("cream", 5))
    hline(d, 22, 24, 6, col("cream", 4))

    # Spreading indigo blot on top sheet (x=10..22, y=2..5)
    px(d, 12, 2, col("navy", 5))
    hline(d, 13, 14, 2, col("navy", 4))
    hline(d, 15, 16, 2, col("navy", 3))
    hline(d, 17, 18, 2, col("navy", 4))
    px(d, 19, 2, col("navy", 5))

    px(d, 10, 3, col("navy", 5))
    px(d, 11, 3, col("navy", 4))
    px(d, 12, 3, col("navy", 3))
    hline(d, 13, 14, 3, col("navy", 1))
    hline(d, 15, 16, 3, col("navy", 0))
    px(d, 17, 3, col("navy", 1))
    px(d, 18, 3, col("navy", 2))
    px(d, 19, 3, col("navy", 3))
    px(d, 20, 3, col("navy", 5))

    px(d, 11, 4, col("navy", 4))
    px(d, 12, 4, col("navy", 2))
    px(d, 13, 4, col("navy", 1))
    px(d, 14, 4, col("navy", 0))
    px(d, 15, 4, col("navy", 2))
    px(d, 16, 4, col("navy", 1))
    hline(d, 17, 18, 4, col("navy", 2))
    px(d, 19, 4, col("navy", 4))
    px(d, 21, 4, col("navy", 3))
    px(d, 22, 4, col("navy", 5))

    px(d, 12, 5, col("navy", 5))
    px(d, 13, 5, col("navy", 4))
    px(d, 14, 5, col("navy", 3))
    hline(d, 15, 16, 5, col("navy", 2))
    px(d, 17, 5, col("navy", 4))
    px(d, 18, 5, col("navy", 5))

    return img


def draw_ointment_slab() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Opaque contact shadow under marble slab and overhanging salve curl
    hline(d, 2, 29, 14, col("ink", 1))
    hline(d, 5, 27, 14, col("ink", 0))
    px(d, 30, 13, col("ink", 1))
    px(d, 30, 12, col("ink", 1))
    hline(d, 13, 18, 15, col("ink", 1))
    hline(d, 14, 17, 15, col("ink", 0))

    # Low rectangular black marble slab (x=1..29, y=3..13) outlined in kuro[0]
    hline(d, 3, 27, 3, col("kuro", 0))
    hline(d, 2, 28, 4, col("kuro", 0))
    rect(d, 1, 5, 29, 13, col("kuro", 0))

    # Polished black marble top plane (y=4..8) with veining
    hline(d, 3, 12, 4, col("kuro", 3))
    hline(d, 13, 27, 4, col("kuro", 2))
    rect(d, 2, 5, 9, 6, col("kuro", 3))
    rect(d, 10, 5, 21, 6, col("kuro", 2))
    rect(d, 22, 5, 28, 6, col("kuro", 1))
    rect(d, 2, 7, 20, 8, col("kuro", 2))
    rect(d, 21, 7, 28, 8, col("kuro", 1))

    px(d, 3, 4, col("kuro", 6))
    px(d, 4, 4, col("kuro", 5))
    px(d, 2, 5, col("kuro", 5))
    px(d, 4, 5, col("kuro", 5))
    px(d, 5, 6, col("kuro", 6))
    px(d, 5, 7, col("kuro", 4))
    px(d, 6, 7, col("kuro", 5))
    px(d, 4, 8, col("kuro", 4))

    px(d, 26, 5, col("kuro", 3))
    px(d, 27, 6, col("kuro", 4))
    px(d, 27, 7, col("kuro", 5))
    px(d, 28, 8, col("kuro", 4))

    # Polished front bevel (y=9) and low vertical front face (y=10..12)
    px(d, 2, 9, col("kuro", 7))
    hline(d, 3, 7, 9, col("kuro", 5))
    hline(d, 8, 12, 9, col("kuro", 4))
    hline(d, 19, 25, 9, col("kuro", 3))
    px(d, 26, 9, col("kuro", 4))
    px(d, 27, 9, col("kuro", 6))
    px(d, 28, 9, col("kuro", 3))

    rect(d, 2, 10, 10, 11, col("kuro", 2))
    rect(d, 11, 10, 28, 11, col("kuro", 1))
    hline(d, 2, 28, 12, col("kuro", 1))

    px(d, 4, 10, col("kuro", 4))
    px(d, 5, 11, col("kuro", 4))
    px(d, 27, 10, col("kuro", 5))
    px(d, 27, 11, col("kuro", 3))
    px(d, 28, 11, col("kuro", 4))
    px(d, 28, 12, col("kuro", 3))

    # Cast shadow from thick salve onto right marble surface
    px(d, 25, 8, col("kuro", 0))

    # Thick fan of mint-green salve outlined in teal[0]
    hline(d, 12, 18, 2, col("teal", 0))
    hline(d, 9, 21, 3, col("teal", 0))
    hline(d, 7, 23, 4, col("teal", 0))
    hline(d, 6, 24, 5, col("teal", 0))
    hline(d, 6, 25, 6, col("teal", 0))
    hline(d, 7, 25, 7, col("teal", 0))
    hline(d, 8, 24, 8, col("teal", 0))

    # Three broad radiating mixing ridges across the salve fan (y=3..7)
    px(d, 12, 3, col("teal", 4))
    hline(d, 13, 14, 3, col("teal", 5))
    px(d, 15, 3, col("teal", 3))
    hline(d, 16, 17, 3, col("teal", 4))
    px(d, 18, 3, col("teal", 2))

    px(d, 9, 4, col("teal", 4))
    px(d, 10, 4, col("coolwhite", 5))
    px(d, 11, 4, col("teal", 5))
    px(d, 12, 4, col("teal", 2))
    px(d, 13, 4, col("teal", 4))
    px(d, 14, 4, col("coolwhite", 5))
    px(d, 15, 4, col("teal", 5))
    px(d, 16, 4, col("teal", 3))
    px(d, 17, 4, col("teal", 2))
    hline(d, 18, 19, 4, col("teal", 5))
    px(d, 20, 4, col("teal", 4))
    px(d, 21, 4, col("teal", 2))

    px(d, 7, 5, col("teal", 4))
    hline(d, 8, 9, 5, col("teal", 5))
    px(d, 10, 5, col("teal", 3))
    px(d, 11, 5, col("teal", 1))
    px(d, 12, 5, col("teal", 2))
    hline(d, 13, 15, 5, col("teal", 5))
    px(d, 16, 5, col("teal", 4))
    px(d, 17, 5, col("teal", 1))
    px(d, 18, 5, col("teal", 2))
    px(d, 19, 5, col("teal", 5))
    px(d, 20, 5, col("coolwhite", 5))
    px(d, 21, 5, col("teal", 4))
    px(d, 22, 5, col("teal", 3))
    px(d, 23, 5, col("teal", 2))

    hline(d, 7, 8, 6, col("teal", 5))
    px(d, 9, 6, col("teal", 4))
    px(d, 10, 6, col("teal", 3))
    px(d, 11, 6, col("teal", 1))
    px(d, 12, 6, col("teal", 2))
    px(d, 13, 6, col("teal", 4))
    hline(d, 14, 15, 6, col("teal", 5))
    px(d, 16, 6, col("teal", 3))
    px(d, 17, 6, col("teal", 2))
    px(d, 18, 6, col("teal", 1))
    px(d, 19, 6, col("teal", 4))
    hline(d, 20, 21, 6, col("teal", 5))
    px(d, 22, 6, col("teal", 4))
    px(d, 23, 6, col("teal", 3))
    px(d, 24, 6, col("teal", 1))

    px(d, 8, 7, col("teal", 4))
    px(d, 9, 7, col("teal", 3))
    px(d, 10, 7, col("teal", 2))
    px(d, 11, 7, col("teal", 1))
    px(d, 12, 7, col("teal", 2))
    px(d, 13, 7, col("teal", 4))
    hline(d, 14, 16, 7, col("teal", 5))
    px(d, 17, 7, col("teal", 3))
    px(d, 18, 7, col("teal", 1))
    px(d, 19, 7, col("teal", 2))
    hline(d, 20, 21, 7, col("teal", 4))
    px(d, 22, 7, col("teal", 3))
    px(d, 23, 7, col("teal", 2))
    px(d, 24, 7, col("teal", 1))

    # Single thick curl spilling over the near front edge (x=12..18, y=8..14)
    rect(d, 12, 8, 18, 9, col("teal", 0))
    hline(d, 12, 17, 10, col("teal", 0))
    rect(d, 12, 11, 18, 12, col("teal", 0))
    hline(d, 13, 17, 13, col("teal", 0))
    hline(d, 14, 16, 14, col("teal", 0))

    px(d, 13, 8, col("teal", 4))
    hline(d, 14, 16, 8, col("teal", 5))
    px(d, 17, 8, col("teal", 3))

    px(d, 13, 9, col("teal", 5))
    px(d, 14, 9, col("coolwhite", 5))
    px(d, 15, 9, col("teal", 5))
    px(d, 16, 9, col("teal", 4))
    px(d, 17, 9, col("teal", 2))

    hline(d, 13, 14, 10, col("teal", 4))
    px(d, 15, 10, col("teal", 3))
    px(d, 16, 10, col("teal", 2))

    px(d, 13, 11, col("teal", 5))
    px(d, 14, 11, col("teal", 4))
    px(d, 15, 11, col("teal", 1))
    px(d, 16, 11, col("teal", 0))
    px(d, 17, 11, col("teal", 5))

    px(d, 13, 12, col("teal", 4))
    px(d, 14, 12, col("teal", 5))
    px(d, 15, 12, col("teal", 4))
    px(d, 16, 12, col("teal", 3))
    px(d, 17, 12, col("teal", 2))

    hline(d, 14, 16, 13, col("teal", 1))

    # Cast shadow of overhanging curl onto marble front face
    px(d, 18, 10, col("kuro", 0))
    vline(d, 19, 10, 12, col("kuro", 0))

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for i, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {i}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at pixel index {i}")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pitch-nodule", (16, 16), draw_pitch_nodule()),
        ("fa-blotting-paper-stack", (32, 16), draw_blotting_paper_stack()),
        ("fa-ointment-slab", (32, 16), draw_ointment_slab()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()