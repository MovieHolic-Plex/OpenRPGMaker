import os
import sys
from PIL import Image

PALETTE = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": [
        "#3a3452",
        "#544c68",
        "#706a80",
        "#908a94",
        "#b0aaa6",
        "#cdc8ba",
        "#e6e2d0",
    ],
    "pavement": [
        "#2a2640",
        "#403a56",
        "#5a546c",
        "#767084",
        "#948e98",
        "#b2aca8",
        "#cec8bc",
    ],
    "asphalt": [
        "#1c1a2c",
        "#2a2838",
        "#3a3848",
        "#4c4a5a",
        "#615f6e",
        "#787684",
    ],
    "steel": [
        "#1c1c2c",
        "#30303f",
        "#484a58",
        "#646874",
        "#848a92",
        "#a8aeb0",
        "#cdd2d0",
    ],
    "tile": [
        "#1e2440",
        "#2c3858",
        "#3e5070",
        "#546a88",
        "#7088a0",
        "#92a8b8",
        "#b8c8d0",
    ],
    "glass": [
        "#0e1630",
        "#162a4a",
        "#224868",
        "#346a86",
        "#5490a8",
        "#86b8c8",
        "#c4e0e4",
    ],
    "white": [
        "#6e6a84",
        "#9490a4",
        "#b4b0be",
        "#d0ccd4",
        "#e4e0e2",
        "#f2eeea",
        "#fcfaf4",
    ],
    "coolwhite": [
        "#5c6480",
        "#8088a0",
        "#a4acbe",
        "#c4cad6",
        "#dde2e8",
        "#eef2f2",
    ],
    "cream": [
        "#5e4f5c",
        "#857466",
        "#ab9a78",
        "#cdbd92",
        "#e4d6a8",
        "#f2e8c4",
        "#faf3dc",
    ],
    "kinari": [
        "#6e5a6a",
        "#94808a",
        "#b8a49e",
        "#d6c4b4",
        "#ecd6c6",
        "#f6ead8",
    ],
    "stone": [
        "#2b203f",
        "#4a3a52",
        "#6d6363",
        "#928484",
        "#aa9a94",
        "#c4b8ac",
        "#dcd4c4",
    ],
    "flagstone": [
        "#2a2a30",
        "#44443e",
        "#605f52",
        "#7e7c68",
        "#9c9a82",
        "#bab8a0",
    ],
    "wood": [
        "#1e1420",
        "#33202a",
        "#4a2e2c",
        "#633f2e",
        "#7e5536",
        "#9b6f44",
        "#b88c5c",
    ],
    "cedar": [
        "#3b2634",
        "#5a3b38",
        "#7a543e",
        "#9a7048",
        "#b88e5c",
        "#d2ac78",
        "#e6c898",
    ],
    "darkwood": [
        "#140c14",
        "#22141c",
        "#331e22",
        "#462a28",
        "#5c3a30",
        "#744e3c",
    ],
    "floorwood": [
        "#3c1e24",
        "#5c3020",
        "#804818",
        "#a4662c",
        "#c48a48",
        "#dcb070",
    ],
    "rooftile": [
        "#2b203f",
        "#562945",
        "#7a3440",
        "#a04a38",
        "#c67832",
        "#e0a04c",
        "#ecdb95",
    ],
    "brick": [
        "#2e1830",
        "#4a2236",
        "#6b2c2b",
        "#893437",
        "#a8503e",
        "#c47452",
        "#dc9c74",
    ],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": [
        "#0e2024",
        "#163428",
        "#204c2c",
        "#2f6a36",
        "#4b8c3c",
        "#73b83e",
        "#a4d468",
    ],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": [
        "#4a2028",
        "#783420",
        "#a85420",
        "#d07a2c",
        "#e8a448",
        "#f6cc7c",
    ],
    "yellow": [
        "#4a3020",
        "#7a5420",
        "#aa8024",
        "#d4ac38",
        "#ecd060",
        "#f8eca0",
    ],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": [
        "#2a2838",
        "#3a3848",
        "#434151",
        "#4c4a5a",
        "#565464",
        "#615f6e",
    ],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": [
        "#1b1a33",
        "#2a2c4a",
        "#3b4263",
        "#51597c",
        "#6a7592",
        "#8a94a8",
        "#adb3ba",
        "#d2d2cc",
    ],
    "ibushi": [
        "#1f1c2e",
        "#302e42",
        "#464558",
        "#5f5f70",
        "#7c7d88",
        "#9c9ca0",
        "#bdbcb6",
        "#dcd9cc",
    ],
    "kuro": [
        "#14121f",
        "#201e30",
        "#2f2e42",
        "#414257",
        "#575a6c",
        "#727685",
        "#949aa2",
        "#b9bdbc",
    ],
    "cha": [
        "#24142a",
        "#3d1f30",
        "#5a2e33",
        "#77423a",
        "#95593f",
        "#b47a4c",
        "#d0a068",
        "#e8c890",
    ],
    "midori": [
        "#12222c",
        "#1c3638",
        "#2a4e48",
        "#3d6a5a",
        "#588868",
        "#7ea67e",
        "#a8c49a",
        "#d0dcb8",
    ],
    "aka": [
        "#2b1430",
        "#4a1c34",
        "#6e2a36",
        "#8e3c38",
        "#ac5640",
        "#c87850",
        "#e0a070",
        "#f0cc9c",
    ],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {hex_to_rgba(h)[:3] for ramp in PALETTE.values() for h in ramp}

LEGEND = {
    ".": (0, 0, 0, 0),
    # Iron / Steel ramp
    "S": hex_to_rgba(PALETTE["steel"][0]),  # #1c1c2c darkest outline
    "s": hex_to_rgba(PALETTE["steel"][1]),  # #30303f dark iron shadow
    "m": hex_to_rgba(PALETTE["steel"][2]),  # #484a58 mid-dark iron
    "M": hex_to_rgba(PALETTE["steel"][3]),  # #646874 mid iron
    "L": hex_to_rgba(PALETTE["steel"][4]),  # #848a92 light iron
    "H": hex_to_rgba(PALETTE["steel"][5]),  # #a8aeb0 highlight iron
    "B": hex_to_rgba(PALETTE["steel"][6]),  # #cdd2d0 bright specular
    # White wax candle ramp
    "w": hex_to_rgba(PALETTE["white"][1]),  # #9490a4 wax outline / dark side
    "c": hex_to_rgba(PALETTE["white"][3]),  # #d0ccd4 wax shaded side
    "W": hex_to_rgba(PALETTE["white"][5]),  # #f2eeea wax lit side
    "C": hex_to_rgba(PALETTE["white"][6]),  # #fcfaf4 wax top rim highlight
    # Flame / Warm glow ramp
    "r": hex_to_rgba(PALETTE["orange"][1]),  # #783420 wick / dark base
    "o": hex_to_rgba(PALETTE["orange"][3]),  # #d07a2c outer flame outline
    "O": hex_to_rgba(PALETTE["orange"][4]),  # #e8a448 mid flame
    "y": hex_to_rgba(PALETTE["yellow"][4]),  # #ecd060 bright yellow flame
    "Y": hex_to_rgba(PALETTE["yellow"][5]),  # #f8eca0 hot core flame
    # Contact shadow
    "k": hex_to_rgba(PALETTE["asphalt"][0]),  # #1c1a2c contact shadow
    "p": hex_to_rgba(PALETTE["pavement"][0]),  # #2a2640 soft outer shadow
}

# 16x32 pixel grid for fa-candelabra in 3/4 top-down view:
# - Top cluster (rows 0-14): 5 lit white candles arranged in a 3/4 oval ring
#   (back-center at y=0, back-left & back-right at y=1, front-left & front-right at y=3)
#   with dripping wax, iron bobeches/drip pans, and curved wrought-iron branches.
# - Central shaft (rows 15-21): vertical wrought-iron stem with decorative nodes.
# - Foot / Base (rows 22-31): wide 3/4 top-down oval base around the shaft.
#   Rows 22-26 form a 5-row deep oval top plane wrapping around the shaft junction (y=23-24),
#   bounded by a clear front rim at row 26-27, with the shaded vertical front face of the foot
#   below it in rows 27-29, bottom outline at row 30, and contact shadow at row 31.
GRID_CANDELABRA = [
    ".......oO.......",  # 00: back-center flame tip
    "...oO..Yy..oO...",  # 01: back-L/R flame tips, back-center flame core
    "...Yy..CW..Yy...",  # 02: back-L/R flame cores, back-center candle top
    ".oO.CW.Wc.CW.oO.",  # 03: front-L/R flame tips, back-L/R tops, back-center body
    ".Yy.Wc.Wc.Wc.Yy.",  # 04: front-L/R flame cores, back-L/R/C candle bodies
    ".CW.Wc.HM.Wc.CW.",  # 05: front-L/R candle tops, back-center iron cup
    ".Wc.HM.Ms.HM.Wc.",  # 06: front-L/R bodies, back-L/R iron cups, center post
    ".Wc.Ms.SL.Ms.Wc.",  # 07: front-L/R bodies, back branches & center post
    ".Wc.SLmMLsMS.Wc.",  # 08: back iron crossbar connecting to center post
    "SHMs.SMHLMssSHMs",  # 09: front-L/R wide iron bobeches (drip pans) & center node
    ".SLM..SLMs..MLs.",  # 10: front cup bases & center hub
    "..SLMmSLMsMMLs..",  # 11: sweeping wrought-iron front arms curving inward
    "...sLMHMLsMLs...",  # 12: iron arms converging toward central junction
    "....SSLMHMLs....",  # 13: lower scroll bracket under arms
    "......SHLMs.....",  # 14: upper shaft collar
    "......SLMs......",  # 15: vertical iron shaft
    "......SLMs......",  # 16: vertical iron shaft
    ".....SHLMss.....",  # 17: decorative mid-shaft knop (ring node)
    "......SLMs......",  # 18: vertical iron shaft
    "......SLMs......",  # 19: vertical iron shaft
    "......SLMs......",  # 20: vertical iron shaft
    ".....SHLMss.....",  # 21: lower shaft collar above base
    "...SSMLSLMMSS...",  # 22: back edge of oval base top surface behind shaft
    "..SMHLLSLMMLMs..",  # 23: oval base top plane wrapping around shaft base
    ".SMHBLMSLMMLMMs.",  # 24: widest part of oval base top surface + shaft junction
    ".SMHLLMMMMMMLMs.",  # 25: front half of oval base top surface (lit from top-left)
    "..SMHHHHHHHHMs..",  # 26: bright front rim separating top oval surface from front face
    ".SMMLLLLLLLLMMs.",  # 27: upper front face of flared foot below the rim
    ".SsMMMMMMMMMMsS.",  # 28: mid front face of foot with cylindrical shading
    ".SssmmmmmmmmssS.",  # 29: lower front face of foot with dark bottom-right shading
    "..SSSSSSSSSSSS..",  # 30: foot bottom outline stepping inward
    "..pkkkkkkkkkkp..",  # 31: grounded contact shadow
]


def validate_and_save(img, out_path):
    if img.size != (16, 32):
        raise ValueError(f"Expected 16x32, got {img.size}")
    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")
    img.save(out_path, "PNG")


def build_sprite(grid):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        if len(row) != w:
            raise ValueError(f"Row {y} has length {len(row)}, expected {w}")
        for x, ch in enumerate(row):
            px[x, y] = LEGEND[ch]
    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    img = build_sprite(GRID_CANDELABRA)
    validate_and_save(img, os.path.join(out_dir, "fa-candelabra.png"))


if __name__ == "__main__":
    main()