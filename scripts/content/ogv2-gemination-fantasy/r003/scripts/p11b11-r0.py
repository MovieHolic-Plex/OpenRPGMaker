import os
import sys
from PIL import Image

PALETTE_HEX = {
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
        "#eef2e2",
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
PALETTE_HEX["coolwhite"][-1] = "#eef2f2"


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


def draw_moon_moth_mobile():
    # Character table mapping single chars to palette RGBA tuples
    C = {
        ".": (0, 0, 0, 0),
        # Soft opaque contact shadow under the wooden stand base
        "z": P["asphalt"][0],
        "x": P["asphalt"][1],
        # Wood stand (upright post, arm, and 3/4 top-down base)
        "0": P["wood"][0],  # wood darkest outline
        "1": P["wood"][1],  # deep shadow
        "2": P["wood"][2],  # dark front face
        "3": P["wood"][3],  # mid-dark wood
        "4": P["wood"][4],  # mid-light top plane
        "5": P["wood"][5],  # light top plane
        "6": P["wood"][6],  # top-left bevel highlight
        # Crescent willow twig & brass/gold ring
        "c": P["cedar"][0],  # twig darkest outline
        "d": P["cedar"][2],  # twig dark
        "e": P["cedar"][4],  # twig mid
        "f": P["cedar"][5],  # twig light
        "g": P["cedar"][6],  # twig highlight
        "y": P["yellow"][3],  # brass cap/ring dark
        "Y": P["yellow"][5],  # brass cap/ring bright
        # Sprouting willow leaves on crescent twig
        "l": P["foliage"][0],  # leaf outline
        "m": P["foliage"][3],  # leaf mid
        "n": P["foliage"][5],  # leaf highlight
        # Silk threads
        "s": P["white"][2],  # shaded silk thread
        "S": P["white"][4],  # lit silk thread
        # Ivory silk moths (cream ramp + kinari fuzzy thorax + yellow antennae)
        "k": P["cream"][0],  # moth wing outline (#5e4f5c)
        "o": P["cream"][1],  # moth body dark
        "p": P["cream"][2],  # wing shadow / vein
        "q": P["cream"][4],  # wing warm ivory mid
        "r": P["cream"][5],  # wing bright ivory
        "w": P["cream"][6],  # wing top-left highlight
        "b": P["kinari"][5],  # fuzzy white-ivory head/thorax
        "a": P["yellow"][4],  # feathery antennae
        # Mint-spotted wing markings (teal ramp)
        "t": P["teal"][2],  # dark mint eye-ring
        "u": P["teal"][4],  # mid mint spot
        "v": P["teal"][5],  # bright mint spot
    }

    grid = [
        # 01234567890123456789012345678901
        ".............0000000000000......",  # 00: Top horizontal arm of wooden stand
        "............066555555554300.....",  # 01: 3/4 top plane of overhanging arm
        "............0322222222205410....",  # 02: Under-bevel of arm + post corner
        ".............0yY0c......04210...",  # 03: Brass swivel hook & right post
        "....ll......ccfgfec......0420...",  # 04: Left leaf tip + top arch of crescent willow twig
        "...lmnl...ccfgfedddc.....0420...",  # 05: Crescent willow twig arch (3/4 top plane lit)
        "....ll...cfgfedcccdedc...0420...",  # 06: Crescent curve opening downward
        "........cfedc..S...cdedc.0420...",  # 07: Center thread S drops from crescent
        ".......cfec....S.....cdec0420...",  # 08: Left/right crescent arms
        ".......cdc...a.S.a....cdc0420...",  # 09: Feathery antennae of Moth 1 (center, broad forward wings)
        "........S.kkkkkbkkkkk..sc0420...",  # 10: Left/right threads + Moth 1 upper wing leading edge
        "........Skwwrrbobrrrqk.s.0420...",  # 11: Moth 1 upper wings + fuzzy thorax
        "........Skwruvqokqvurk.s.0420...",  # 12: Moth 1 mint eye-spots (teal/mint)
        "......a.Skrrutqokqturk.s.0420...",  # 13: Moth 1 eye-spot rings + Moth 2 antenna
        "....kkkkkbkrrqqokqqpqk.s.0420...",  # 14: Moth 2 top edge + Moth 1 lower wings
        "...kwwrrbokkkrqkkqpkkk.s.0420...",  # 15: Moth 2 upper wings + Moth 1 hindwing base
        "...kwruvqrrqkkrkkqkks..s.0420...",  # 16: Moth 2 mint spots + Moth 1 swallowtail streamers
        "...krrvtqrurk.k..k..s.a..0420...",  # 17: Moth 2 wings + Moth 1 tail tips + Moth 3 antenna
        "....krrqqqpqk......kkkkkbk420...",  # 18: Moth 2 lower wings + Moth 3 (right, lowest) top edge
        ".....kkkrqpkk.....kwwrrbok420...",  # 19: Moth 2 hindwings + Moth 3 upper wings
        ".......kkrqk.....kwruvqrrk420...",  # 20: Moth 2 tails + Moth 3 mint spots
        ".......k..k......krrvtqruk420...",  # 21: Moth 2 tail tips + Moth 3 lower wings
        "..................krrqqpqk420...",  # 22: Moth 3 lower wing shading
        "................000kkkrqkk420...",  # 23: Stand base back edge + Moth 3 hindwings
        ".............00055544kkrk04200..",  # 24: 3/4 top plane of wooden stand base + Moth 3 tail
        "...........00666655554k.k042140.",  # 25: Wide oval wooden base top plane (top-left lit)
        "..........0665555555544445421440",  # 26: Wooden base top plane + post juncture
        ".........065555554440yYYy0444330",  # 27: Brass collar at base of upright post
        ".........05544444444400003333210",  # 28: Base top front rim (4 rows of top plane visible)
        ".........03322222222222222211110",  # 29: Base front vertical thickness face (shaded right)
        "........z0011222222222221111100z",  # 30: Base bottom outline + soft contact shadow
        ".........zz000000000000000000zz.",  # 31: Base bottom rim & grounding contact shadow
    ]

    assert len(grid) == 32, f"Expected 32 rows, got {len(grid)}"
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    for y, row in enumerate(grid):
        assert len(row) == 32, f"Row {y} length is {len(row)}, expected 32"
        for x, ch in enumerate(row):
            px[x, y] = C[ch]

    return img


def verify_sprite(img, sprite_id):
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid size {img.size}, expected (32, 32)")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r},{g},{b}) at ({x},{y}) not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-moon-moth-mobile"
    img = draw_moon_moth_mobile()
    verify_sprite(img, sprite_id)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
    main()