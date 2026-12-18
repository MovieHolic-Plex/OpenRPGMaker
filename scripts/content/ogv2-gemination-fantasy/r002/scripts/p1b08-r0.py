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
    "green": [
        "#0e2a2c",
        "#164838",
        "#247048",
        "#3c9858",
        "#68bc74",
        "#a0dca0",
    ],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": [
        "#2c1024",
        "#4c1428",
        "#701c2c",
        "#942c30",
        "#b44c3c",
        "#d07850",
    ],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": [
        "#604034",
        "#7e5c44",
        "#8d6b4f",
        "#9c7a5a",
        "#a98866",
        "#b89a78",
    ],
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


def build_from_grid(grid, cmap):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        if len(row) != w:
            raise ValueError(f"Row {y} length {len(row)} != {w}")
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = hex_to_rgba(cmap[ch])
    return img


def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: Color ({r},{g},{b}) at ({x},{y}) not in palette"
                )


def make_bookends():
    cmap = {
        "s": PALETTE["ink"][0],
        "S": PALETTE["ink"][1],
        # Bronze bookends (floorwood ramp)
        "b": PALETTE["floorwood"][0],
        "B": PALETTE["floorwood"][1],
        "c": PALETTE["floorwood"][2],
        "d": PALETTE["floorwood"][3],
        "e": PALETTE["floorwood"][4],
        "f": PALETTE["floorwood"][5],
        # Plum book spines (pink ramp)
        "p": PALETTE["pink"][0],
        "P": PALETTE["pink"][1],
        "q": PALETTE["pink"][2],
        "r": PALETTE["pink"][3],
        "t": PALETTE["pink"][4],
        # Cream book spine & pages (cream ramp)
        "k": PALETTE["cream"][0],
        "K": PALETTE["cream"][1],
        "m": PALETTE["cream"][2],
        "n": PALETTE["cream"][3],
        "o": PALETTE["cream"][4],
        "u": PALETTE["cream"][5],
        "v": PALETTE["cream"][6],
        # Gilt details (yellow ramp)
        "g": PALETTE["yellow"][3],
        "G": PALETTE["yellow"][4],
    }

    # 32x16: Two bronze whale-tail bookends bracketing 3 slim upright volumes
    # (Plum, Cream, Plum) with pale page tops in 3/4 top-down perspective.
    grid = [
        "..........ppppkkkkpppp..........",
        ".........ptrrpkuunktrrp.........",
        ".bbb.bbb.puovpkovnkuovp.bbb.bbb.",
        "bfebbfeb.puovpkovnkuovp.befbbefb",
        "bdeccecb.puovpkovnkuovp.bcedccdb",
        ".bddddb..ptqppknnmkqrrp..bddccb.",
        "..bdedbb.prqqpkonmkqPpp.bbdccb..",
        "...bdedb.pGGgpkkkkpGGgp.bdccb...",
        "...bdedbbprqqpkGGmkqPppbbdccb...",
        "...bdedfbptqqpkonmkqPppbdeccb...",
        "..bdedfeBprqqpkonmkqPppBdecccb..",
        ".bdeddcBBpGGgpknnmkGGgpBBdcccdb.",
        ".bddddcBBprqqpkmmmkqPppBBdcccdb.",
        ".bBBBBbBbpPPPpkKKKkpPPpbBbBBBBb.",
        ".sbbbbbbspppppskkksppppsbbbbbbbs",
        "..sSSSSSSSSSSSSSSSSSSSSSSSSSSSs.",
    ]
    return build_from_grid(grid, cmap)


def make_magnifying_lens():
    cmap = {
        "s": PALETTE["ink"][0],
        "S": PALETTE["ink"][1],
        # Brass arm, bezel, thumb screw (yellow ramp)
        "y": PALETTE["yellow"][0],
        "Y": PALETTE["yellow"][1],
        "a": PALETTE["yellow"][2],
        "b": PALETTE["yellow"][3],
        "c": PALETTE["yellow"][4],
        "d": PALETTE["yellow"][5],
        # Pale-blue reading lens (glass ramp)
        "g": PALETTE["glass"][0],
        "G": PALETTE["glass"][1],
        "h": PALETTE["glass"][2],
        "i": PALETTE["glass"][3],
        "j": PALETTE["glass"][4],
        "k": PALETTE["glass"][5],
        "l": PALETTE["glass"][6],
        # Heavy horseshoe foot (steel ramp)
        "t": PALETTE["steel"][0],
        "T": PALETTE["steel"][1],
        "u": PALETTE["steel"][2],
        "v": PALETTE["steel"][3],
        "w": PALETTE["steel"][4],
        "x": PALETTE["steel"][5],
    }

    # 16x32: Round pale-blue reading lens tilted forward on a jointed brass arm,
    # with a thumb screw above the heavy horseshoe foot in 3/4 top-down view.
    grid = [
        "....yyyyyy......",
        "..yyddccbayy....",
        ".ydcbgggggayy...",
        ".ycbgkllkjgby...",
        "ydbgkljjjjigby..",
        "ycbgklljjjihay..",
        "ybgkkljjjiihgy..",
        "ybgkjjjiiihhgy..",
        "ybgjjiiihhhGgy..",
        "yabgiiihhhGgYy..",
        ".yabgggggggYy...",
        ".yYabbbbbbaYy...",
        "..yyYYYYYYyy....",
        "....yyyyyyyyy...",
        ".........ydcby..",
        ".........ycbay..",
        "........yycby...",
        ".......ydcbay...",
        ".......ybaYy....",
        "......yybay.....",
        "......ydcby.....",
        ".....yydcbayyyy.",
        "....ttttbaydcby.",
        "...twwvutyydcay.",
        "..twxwvuttyYYYY.",
        ".twxvuuttttut...",
        ".twvutt..tuvut..",
        ".twvt....tvwvut.",
        ".tuut....tuvvut.",
        ".tTTt....ttTTTt.",
        ".sttts...sttttts",
        "..sSSs....sSSSs.",
    ]
    return build_from_grid(grid, cmap)


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-library-bookends": (make_bookends(), (32, 16)),
        "fa-magnifying-lens": (make_magnifying_lens(), (16, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(
                f"{sprite_id}: Expected size {expected_size}, got {img.size}"
            )
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
    main()