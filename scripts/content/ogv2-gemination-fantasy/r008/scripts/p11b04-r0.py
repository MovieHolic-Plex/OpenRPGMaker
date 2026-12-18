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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def get_allowed_rgb():
    allowed = set()
    for ramp in PALETTE.values():
        for hex_str in ramp:
            r, g, b, _ = hex_to_rgba(hex_str)
            allowed.add((r, g, b))
    return allowed


def draw_elven_silver_conch():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    c = {
        # Shell outlines & spiral suture
        "K": hex_to_rgba(PALETTE["steel"][0]),      # #1c1c2c shaded right/lip outline
        "S": hex_to_rgba(PALETTE["steel"][1]),      # #30303f sunlit top-left outline & main spiral
        "D": hex_to_rgba(PALETTE["coolwhite"][0]),  # #5c6480 upper lit spiral groove
        "O": hex_to_rgba(PALETTE["midori"][0]),     # #12222c deep silver-green bottom outline
        "M": hex_to_rgba(PALETTE["midori"][2]),     # #2a4e48 deep inner spiral apex
        # Silver-white & subtle silver-green shell body
        "a": hex_to_rgba(PALETTE["coolwhite"][1]),  # #8088a0
        "b": hex_to_rgba(PALETTE["coolwhite"][2]),  # #a4acbe
        "w": hex_to_rgba(PALETTE["coolwhite"][3]),  # #c4cad6
        "W": hex_to_rgba(PALETTE["coolwhite"][4]),  # #dde2e8
        "H": hex_to_rgba(PALETTE["coolwhite"][5]),  # #eef2f2
        "*": hex_to_rgba(PALETTE["white"][6]),      # #fcfaf4 specular ridge highlight
        "c": hex_to_rgba(PALETTE["midori"][5]),     # #7ea67e silver-green moss reflection
        "C": hex_to_rgba(PALETTE["midori"][6]),     # #a8c49a pale silver-green sheen
        "E": hex_to_rgba(PALETTE["midori"][7]),     # #d0dcb8 elven silver-green highlight glint
        # Peach-colored wide aperture (inner throat to flared lip)
        "z": hex_to_rgba(PALETTE["aka"][0]),        # #2b1430 inner columella cavity edge
        "k": hex_to_rgba(PALETTE["aka"][1]),        # #4a1c34 deep hollow throat shadow
        "p": hex_to_rgba(PALETTE["aka"][2]),        # #6e2a36 dark inner cavity
        "q": hex_to_rgba(PALETTE["aka"][3]),        # #8e3c38 warm inner wall shadow
        "u": hex_to_rgba(PALETTE["aka"][4]),        # #ac5640 mid coral-peach
        "r": hex_to_rgba(PALETTE["aka"][5]),        # #c87850 rich peach
        "P": hex_to_rgba(PALETTE["aka"][6]),        # #e0a070 glowing peach inner lip
        "L": hex_to_rgba(PALETTE["aka"][7]),        # #f0cc9c bright creamy peach flare
        "N": hex_to_rgba(PALETTE["pink"][5]),       # #f4c8cc pearly nacre lip highlight
        # Velvet moss cushion & contact shadow
        "f": hex_to_rgba(PALETTE["foliage"][0]),    # #0e2024 deep opaque contact shadow
        "g": hex_to_rgba(PALETTE["foliage"][2]),    # #204c2c deep moss crevice
        "G": hex_to_rgba(PALETTE["foliage"][4]),    # #4b8c3c lush velvet moss accent
        "m": hex_to_rgba(PALETTE["moss"][0]),       # #232a1c dark olive moss outline
        "1": hex_to_rgba(PALETTE["moss"][1]),       # #3a4526 dark moss front/base
        "2": hex_to_rgba(PALETTE["moss"][2]),       # #566432 mid-dark moss
        "3": hex_to_rgba(PALETTE["moss"][3]),       # #768644 mid-light moss cushion
        "4": hex_to_rgba(PALETTE["moss"][4]),       # #98a85e bright moss top-left
        "5": hex_to_rgba(PALETTE["moss"][5]),       # #bcc884 bright velvet moss tip
    }

    # 1. Base velvet moss cushion silhouette & contact shadow plane via ImageDraw polygons
    draw.polygon(
        [(2, 9), (5, 9), (29, 9), (30, 10), (30, 13), (28, 15), (4, 15), (1, 13), (1, 10)],
        fill=c["2"],
        outline=c["m"],
    )
    draw.rectangle([9, 13, 24, 14], fill=c["f"])

    # 2. Big round coiled snail shell dome & flared front-right hood base
    draw.polygon(
        [
            (12, 0), (17, 0), (21, 2), (23, 4), (26, 6), (28, 8),
            (28, 10), (26, 12), (24, 13), (9, 13), (6, 10), (5, 8),
            (5, 6), (7, 3), (10, 1),
        ],
        fill=c["W"],
        outline=c["S"],
    )

    # 3. Wide peach aperture base facing front-right / viewer
    draw.polygon(
        [(20, 7), (25, 7), (26, 8), (26, 10), (25, 11), (24, 12), (19, 12), (19, 9)],
        fill=c["P"],
    )

    # 4. Exact pixel refinement pass: 2.5-turn continuous spiral line, high 3/4 top ridge,
    #    concave peach throat shading, flared silver peristome lip, and organic moss lobes
    blueprint = [
        "............SSSSSS..............",
        "..........SSH***HWSS............",
        "........SSWH**HHEWWwSS..........",
        ".......SWHWwDDDDSSwWHWS.........",
        "......SWHWwDWH*HWwSwWHWS........",
        "......SHWwDWwDSSwWwSwWHWSS......",
        ".....SWHWSWwDH*HSWwSawWH*HS.....",
        ".....SWHWSWwS*MWwSWazkprPLHK....",
        ".....SWWwSWwSWwMwSwbzkkqrPLHK...",
        "..mmmSwWbSWwaSSawSbzkpurPLNWKm..",
        ".m4543OCwbSwWEWwSbazpqurPLNWK4m.",
        ".m343G2OcbaSSSSSaczqurPPLNwK34m.",
        ".m2321g3OcbCwWwCbczurPLLNWK232m.",
        ".m1221g21OOOOOOOOOKbwWwbKK1211m.",
        "..mm12321fffm121ffffm121f1221m..",
        "....mmmmm....mmm.....mmm.mmmm...",
    ]

    for y, row in enumerate(blueprint):
        if len(row) != 32:
            raise ValueError(f"Blueprint row {y} width is {len(row)}, expected 32")
        for x, ch in enumerate(row):
            if ch == ".":
                img.putpixel((x, y), (0, 0, 0, 0))
            else:
                draw.point((x, y), fill=c[ch])

    return img


def validate_sprite(img, expected_size, allowed_rgb):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Pixel {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = get_allowed_rgb()
    sprite = draw_elven_silver_conch()
    validate_sprite(sprite, (32, 16), allowed_rgb)

    out_path = os.path.join(out_dir, "fa-elven-silver-conch.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()