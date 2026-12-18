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


ALLOWED_RGB = set()
for ramp in PALETTE.values():
    for c in ramp:
        ALLOWED_RGB.add(hex_to_rgba(c)[:3])


def draw_buoy():
    # Character tokens mapped directly to exact palette ramp indices
    T = {
        ".": (0, 0, 0, 0),
        # Steel (Iron frame, cage, base, chain)
        "S": hex_to_rgba(PALETTE["steel"][0]),
        "s": hex_to_rgba(PALETTE["steel"][1]),
        "m": hex_to_rgba(PALETTE["steel"][2]),
        "M": hex_to_rgba(PALETTE["steel"][3]),
        "L": hex_to_rgba(PALETTE["steel"][4]),
        "H": hex_to_rgba(PALETTE["steel"][5]),
        # Yellow (Beacon lamp inside top cage)
        "y": hex_to_rgba(PALETTE["yellow"][1]),
        "Y": hex_to_rgba(PALETTE["yellow"][3]),
        "B": hex_to_rgba(PALETTE["yellow"][4]),
        "W": hex_to_rgba(PALETTE["yellow"][5]),
        # Red (Painted iron body bands & top plane)
        "R": hex_to_rgba(PALETTE["red"][0]),
        "r": hex_to_rgba(PALETTE["red"][1]),
        "1": hex_to_rgba(PALETTE["red"][2]),
        "2": hex_to_rgba(PALETTE["red"][3]),
        "3": hex_to_rgba(PALETTE["red"][4]),
        "4": hex_to_rgba(PALETTE["red"][5]),
        # Cream / Ivory (Broad white-ivory middle band)
        "C": hex_to_rgba(PALETTE["cream"][0]),
        "c": hex_to_rgba(PALETTE["cream"][1]),
        "5": hex_to_rgba(PALETTE["cream"][3]),
        "6": hex_to_rgba(PALETTE["cream"][4]),
        "7": hex_to_rgba(PALETTE["cream"][5]),
        "8": hex_to_rgba(PALETTE["cream"][6]),
        # Darkwood (Black timber chock wedges)
        "D": hex_to_rgba(PALETTE["darkwood"][0]),
        "d": hex_to_rgba(PALETTE["darkwood"][1]),
        "w": hex_to_rgba(PALETTE["darkwood"][2]),
        "u": hex_to_rgba(PALETTE["darkwood"][3]),
        "U": hex_to_rgba(PALETTE["darkwood"][4]),
        # Contact Shadow (Opaque dark asphalt)
        "a": hex_to_rgba(PALETTE["asphalt"][0]),
        "A": hex_to_rgba(PALETTE["asphalt"][1]),
    }

    # 16x32 pixel grid:
    # - y=1..7: Iron cage + triangular fin crown + glowing beacon lamp
    # - y=8..13: 3/4 top-down upper red conical cap with visible top ring plane
    # - y=14..19: Broad ivory/white horizontal stripe around pear-shaped belly with 3/4 curve
    # - y=20..23: Bold lower red band tapering down into the base
    # - y=24..28: Round heavy iron base resting inside a black timber chock
    # - y=27..30: Short heavy iron anchor chain draped onto the ground + contact shadow
    grid = [
        "................",  # 0
        ".......SS.......",  # 1  Triangular fin peak on crown
        "......SMsS......",  # 2  Top cap of iron cage
        ".....SLMmsS.....",  # 3  3/4 top ring of iron cage
        ".....SMWBSs.....",  # 4  Cage bars + glowing beacon lamp (top-left highlight)
        ".....SmYysS.....",  # 5  Cage bars + lamp core
        ".....SsMMSs.....",  # 6  Cage lower collar
        "....RSR432rR....",  # 7  Top red rim (3/4 perspective ellipse top)
        "...R3443221rR...",  # 8  Visible top plane of conical crown (lit from top-left)
        "...R2334321rR...",  # 9  Upper red cone transitioning to front face
        "..R234432211rR..",  # 10 Widening conical body (upper red band)
        "..R23432211rrR..",  # 11 Upper red band shading right
        ".R234432211rrR..",  # 12 Pear belly swell (left edge)
        ".R12332211rrrR..",  # 13 Bottom edge of upper red band (curved 3/4)
        ".C67887655ccCC..",  # 14 Broad ivory/white stripe (top curve)
        ".C788876655ccC..",  # 15 Ivory stripe (bright top-left specular)
        ".C678876655ccC..",  # 16 Ivory stripe (full pear belly width, 14px wide)
        ".C56776655cccC..",  # 17 Ivory stripe lower belly
        "..C5677655ccC...",  # 18 Ivory stripe tapering + 3/4 curved bottom seam
        "..R267655c1rrR..",  # 19 Curved transition into lower red band
        "..R23432211rrR..",  # 20 Bold lower red band
        "..R1233211rrrR..",  # 21 Lower red band tapering down
        "...R12211rrrR...",  # 22 Lower red band base neck
        "..SLM1211rrsS...",  # 23 Iron base upper collar ring
        ".DSHLMmmmmssSD..",  # 24 Round iron base + top corners of black timber chock
        ".DuUSHLMMmsSuD..",  # 25 Timber chock blocks cradling round iron base
        ".DwuUSSSSSwudD..",  # 26 Heavy black timber chock crossbeam & iron base bottom
        ".aDwwdDSSMSddS..",  # 27 Chock feet + chain shackles emerging at bottom-right
        "..aaDDD.SLmSHLS.",  # 28 Contact shadow + iron chain links on ground
        ".........SSsLMsS",  # 29 Short heavy iron chain resting on ground
        "...........aSSSa",  # 30 Chain end link + opaque contact shadow
        "................",  # 31
    ]

    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            px[x, y] = T[ch]
    return img


def verify_sprite(img):
    w, h = img.size
    assert (w, h) == (16, 32), f"Invalid size: {w}x{h}"
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color {(r, g, b)} at ({x}, {y}) not in palette"
                )


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out_dir, exist_ok=True)
    img = draw_buoy()
    verify_sprite(img)
    out_path = os.path.join(out_dir, "fa-harbor-grounded-buoy.png")
    img.save(out_path)


if __name__ == "__main__":
    main()