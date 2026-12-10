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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PALETTE.values()
    for rgba in colors
}


def stamp_grid(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
    expected_w: int,
) -> None:
    for dy, row in enumerate(rows):
        if len(row) != expected_w:
            raise ValueError(f"Row {dy} has width {len(row)}, expected {expected_w}")
        for dx, ch in enumerate(row):
            if ch != ".":
                draw.point((x0 + dx, y0 + dy), fill=cmap[ch])


def draw_seven_league_slippers() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cmap = {
        "p": PALETTE["pink"][0],      # dark plum upper outline
        "b": PALETTE["brick"][0],     # deep aubergine-plum shaded outline
        "1": PALETTE["rooftile"][1],  # deep plum shadow
        "D": PALETTE["pink"][1],      # mid-dark plum front face
        "M": PALETTE["pink"][2],      # mid plum
        "L": PALETTE["pink"][3],      # lit 3/4 top-plane plum
        "H": PALETTE["pink"][4],      # bright plum velvet highlight
        "g": PALETTE["yellow"][0],    # dark gold outline
        "c": PALETTE["yellow"][1],    # deep gold cavity shadow
        "w": PALETTE["yellow"][2],    # warm mid gold interior & sole
        "G": PALETTE["yellow"][3],    # bright gold rim
        "Y": PALETTE["yellow"][4],    # light gold collar highlight
        "Z": PALETTE["yellow"][5],    # specular gold gleam
        "s": PALETTE["ink"][1],       # soft contact shadow
        "S": PALETTE["ink"][0],       # deep contact shadow
    }

    # Contact shadow base laid down first with explicit rectangle/line strokes
    draw.line([(5, 15), (13, 15)], fill=cmap["s"])
    draw.line([(7, 15), (12, 15)], fill=cmap["S"])
    draw.line([(18, 15), (26, 15)], fill=cmap["s"])
    draw.line([(19, 15), (24, 15)], fill=cmap["S"])

    rows = [
        "................................",
        "..pppp....................pppp..",
        ".pHLLMp..................pHLLMp.",
        "pHLMpMDp................pLMpMD1b",
        "pHLp.pDp.gGYYGg..gYYGGg.pLp.pMDb",
        "pLMp..p.gZYccwGggZcccwGg.p..pMDb",
        "pLMLppppMGccwwYggYccwwGMppppLMDb",
        "pLMLHHLLMGcwGGYggYcwwGGLHHLMMD1b",
        "pDMMLLLMDgYYYGGppgYYYGgMLLLMMD1b",
        ".pDMMMMD1DggggDppMggggDDMMMDD1b.",
        ".b1DMMDDDMDDD11bpMDDDD11DMDD11b.",
        "..b11DD11D11111bbD1111111D111b..",
        "...bb111111111bbb1111111111bb...",
        "...sbgGGGwwwwcgSSgGwwwwcccgbs...",
        "..ssSgggggggggSSSSgggggggggSss..",
        ".....ssSSSSSSss..ssSSSSSSss.....",
    ]
    stamp_grid(draw, 0, 0, rows, cmap, 32)
    return img


def draw_moon_phase_nesting_box() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    n0 = PALETTE["navy"][0]
    n1 = PALETTE["navy"][1]
    n2 = PALETTE["navy"][2]
    n3 = PALETTE["navy"][3]
    n4 = PALETTE["navy"][4]
    n5 = PALETTE["navy"][5]
    s0 = PALETTE["ink"][0]
    s1 = PALETTE["ink"][1]

    # Contact shadow under flat midnight-blue base
    draw.line([(2, 30), (29, 30)], fill=s1)
    draw.line([(3, 30), (28, 30)], fill=s0)
    draw.point((1, 29), fill=s1)
    draw.point((30, 29), fill=s1)

    # Flat midnight-blue base: 3/4 top plane (y=14..26) + front slab face (y=27..29)
    draw.polygon([(4, 14), (28, 14), (30, 26), (1, 26)], fill=n3)
    for y in range(14, 27):
        t = (y - 14) / 12.0
        xl = int(round(4 - 3 * t))
        xr = int(round(28 + 2 * t))
        for x in range(xl + 1, xr):
            if y == 15:
                draw.point((x, y), fill=n4 if x < 20 else n3)
            elif x == xl + 1:
                draw.point((x, y), fill=n4)
            elif x + y >= 45:
                draw.point((x, y), fill=n2)
        draw.point((xl, y), fill=n0)
        draw.point((xr, y), fill=n0)

    draw.line([(4, 14), (28, 14)], fill=n0)
    draw.point((5, 15), fill=n5)

    # Front bevel lip at y=26
    draw.line([(2, 26), (15, 26)], fill=n4)
    draw.line([(16, 26), (24, 26)], fill=n3)
    draw.line([(25, 26), (29, 26)], fill=n2)
    draw.point((2, 26), fill=n5)

    # Front face of midnight-blue base (y=27..29)
    draw.rectangle([1, 27, 30, 28], fill=n1)
    draw.rectangle([2, 27, 15, 28], fill=n2)
    draw.line([(3, 27), (12, 27)], fill=n3)
    draw.line([(1, 27), (1, 28)], fill=n0)
    draw.line([(30, 27), (30, 28)], fill=n0)
    draw.line([(2, 29), (29, 29)], fill=n0)

    # Cast shadows of the 3 silver crescents onto the midnight-blue base
    draw.rectangle([20, 18, 28, 20], fill=n1)
    draw.rectangle([21, 19, 26, 20], fill=n0)
    draw.rectangle([13, 21, 22, 23], fill=n1)
    draw.rectangle([14, 22, 20, 23], fill=n0)
    draw.rectangle([6, 24, 16, 25], fill=n1)
    draw.line([(7, 25), (14, 25)], fill=n0)

    cmap_silver = {
        "k": PALETTE["steel"][0],      # dark steel outline
        "1": PALETTE["steel"][1],      # deep recessed cavity back wall
        "2": PALETTE["steel"][2],      # inner side/top cavity wall
        "3": PALETTE["steel"][3],      # inner curved floor shadow
        "4": PALETTE["steel"][4],      # lit inner floor & shaded right rim
        "5": PALETTE["steel"][5],      # mid silver front frame & roof
        "6": PALETTE["steel"][6],      # bright silver 3/4 top roof & front rim
        "7": PALETTE["coolwhite"][4],  # bright silver highlight
        "8": PALETTE["coolwhite"][5],  # specular top-left crest gleam
    }

    # Box 3: Smallest open-front thick silver crescent (back-right, peeking past Box 2)
    box3 = [
        "...kkkkk...",
        "..k87666k..",
        ".k8766655k.",
        "k767776654k",
        "k75kkkkk54k",
        "k65k2111k4k",
        "k65k21kkkk.",
        "k65k21k....",
        "k65k21k....",
        "k65k21k....",
        "k65k34kkk..",
        "k55k44465k.",
        ".k5555554k.",
        ".k544444k..",
        "..kkkkkk...",
    ]

    # Box 2: Medium open-front thick silver crescent (middle, peeking past Box 1)
    box2 = [
        "....kkkkkk...",
        "...k877666k..",
        "..k87666655k.",
        ".k8766666654k",
        "k76787777665k",
        "k755kkkkkk54k",
        "k765k22111k4k",
        "k665k21111k4k",
        "k655k211kkkk.",
        "k655k21k.....",
        "k655k21k.....",
        "k655k21k.....",
        "k655k21k.....",
        "k655k23kk....",
        "k555k344kkk..",
        ".k55k444465k.",
        ".k555555554k.",
        "..k54444444k.",
        "...k444444k..",
        "....kkkkkk...",
    ]

    # Box 1: Largest open-front thick silver crescent (front-left)
    box1 = [
        "....kkkkkkk...",
        "...k8877666k..",
        "..k877666655k.",
        ".k87766666654k",
        ".k77666666654k",
        "k876788777765k",
        "k765kkkkkkk54k",
        "k765k221111k4k",
        "k765k221111k4k",
        "k665k2111kkkk.",
        "k655k211k.....",
        "k655k211k.....",
        "k655k211k.....",
        "k655k211k.....",
        "k655k211k.....",
        "k655k211k.....",
        "k655k213kk....",
        "k555k2344kkk..",
        ".k55k3444466k.",
        ".k55k44444565k",
        ".k55555555554k",
        "..k5544444444k",
        "...k54444444k.",
        "....k444444k..",
        ".....kkkkkk...",
    ]

    stamp_grid(draw, 18, 5, box3, cmap_silver, 11)
    stamp_grid(draw, 10, 3, box2, cmap_silver, 13)
    stamp_grid(draw, 2, 1, box1, cmap_silver, 14)
    return img


def draw_sleeping_cloud_footstool() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cmap = {
        "o": PALETTE["coolwhite"][0],  # dark cool-white outline on lit top/left
        "d": PALETTE["tile"][0],       # dark slate-blue outline on shaded right
        "W": PALETTE["white"][6],      # pure cloud crown highlight
        "E": PALETTE["coolwhite"][5],  # bright padded cloud top
        "D": PALETTE["coolwhite"][4],  # mid-light cloud top
        "C": PALETTE["coolwhite"][3],  # soft upholstery valley/crease
        "A": PALETTE["coolwhite"][2],  # deeper padded seam & right curve shade
        "b": PALETTE["blue"][5],       # sky-blue lower scallop shading
        "B": PALETTE["blue"][4],       # mid sky-blue scallop underside
        "M": PALETTE["blue"][3],       # rich blue shadow under scalloped front
        "N": PALETTE["blue"][2],       # deep blue shadow under scallops
        "U": PALETTE["blue"][1],       # dark blue overhang shadow
        "K": PALETTE["blue"][0],       # darkest blue underside outline
        "g": PALETTE["yellow"][0],     # dark gold foot outline
        "1": PALETTE["yellow"][1],     # dark gold foot shadow
        "2": PALETTE["yellow"][2],     # mid gold foot
        "3": PALETTE["yellow"][3],     # bright gold foot
        "4": PALETTE["yellow"][4],     # light gold foot highlight
        "5": PALETTE["yellow"][5],     # specular gold foot glint
        "s": PALETTE["ink"][1],        # soft contact shadow
        "S": PALETTE["ink"][0],        # deep contact shadow under feet
    }

    # Base contact shadow band
    draw.rectangle([5, 15, 26, 15], fill=cmap["s"])
    draw.rectangle([6, 15, 8, 15], fill=cmap["S"])
    draw.rectangle([23, 15, 25, 15], fill=cmap["S"])

    rows = [
        ".............oooooo.............",
        ".....oooo..ooWWWWEEoo..oooo.....",
        "...ooWWWEooWWWWWWEEEDooWWEEoo...",
        "..oWWWWEEECDWWWWEEEDCDWWEEEDDd..",
        ".oWWWWEEEDADWEEEEEEDADEEEEDDDCd.",
        ".oWWEEEEEDCDWEEEEEEDCDEEEDDCCAd.",
        "oWWEEWWEEDCDEWWWEEEDCDEWEEDDCAAd",
        "oEEWWEEEDDCADWWEEEEDCADEEEDDCAbd",
        "oDDEEEEDDCbBDEEEEDDCbBCDDCCbbbBK",
        ".obbDDCCbbBMbDDDCCbbBMbCCbbBBBK.",
        "..KBBbbbBBMNBBbbbbBBMNBBbbBBMK..",
        "...KKMMMMMNUNMBBBBMMNUMMMMMKK...",
        "....Kg431gUUNMMMMMNUUUg321gK....",
        "...sKg542gKKKUUUUUUKKKg431gKs...",
        "...ssSgggSsssKKKKKKsssSgggSss...",
        ".....sSSSs..ssSSSSss..sSSSs.....",
    ]
    stamp_grid(draw, 0, 0, rows, cmap, 32)
    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-seven-league-slippers", (32, 16), draw_seven_league_slippers()),
        ("fa-moon-phase-nesting-box", (32, 32), draw_moon_phase_nesting_box()),
        ("fa-sleeping-cloud-footstool", (32, 16), draw_sleeping_cloud_footstool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()