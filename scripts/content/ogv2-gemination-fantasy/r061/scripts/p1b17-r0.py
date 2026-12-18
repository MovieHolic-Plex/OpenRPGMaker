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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_allowed_rgb() -> set[tuple[int, int, int]]:
    allowed = set()
    for ramp in PALETTE.values():
        for c in ramp:
            r, g, b, _ = hex_to_rgba(c)
            allowed.add((r, g, b))
    return allowed


def plot_grid(draw: ImageDraw.ImageDraw, x0: int, y0: int, rows: list[str], cmap: dict[str, tuple[int, int, int, int]]) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                draw.point((x0 + dx, y0 + dy), fill=cmap[ch])


def draw_split_hazel_coppice() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    bark = {str(i): hex_to_rgba(c) for i, c in enumerate(PALETTE["soil"])}
    bronze = {str(i): hex_to_rgba(c) for i, c in enumerate(PALETTE["floorwood"])}
    shadow = {
        "S": hex_to_rgba(PALETTE["ink"][0]),
        "s": hex_to_rgba(PALETTE["ink"][1]),
    }
    wood_and_shadow = {**bark, **shadow}

    # 1. Soft opaque ground contact shadow under the low root crown
    draw.rectangle([6, 26, 25, 26], fill=shadow["s"])
    draw.rectangle([5, 27, 26, 28], fill=shadow["s"])
    draw.rectangle([6, 27, 25, 28], fill=shadow["S"])
    draw.rectangle([6, 29, 26, 29], fill=shadow["s"])
    draw.rectangle([8, 29, 24, 29], fill=shadow["S"])
    draw.rectangle([9, 30, 23, 30], fill=shadow["s"])
    draw.rectangle([12, 30, 20, 30], fill=shadow["S"])

    # 2. Four stout hazel stems fanning from the single low root crown
    # Back-left stem (Stem BL)
    stem_bl = [
        (9, 11, "0110"),
        (10, 12, "0320"),
        (10, 13, "0430"),
        (11, 14, "0530"),
        (11, 15, "0420"),
        (11, 16, "0430"),
        (11, 17, "0320"),
        (11, 18, "0530"),
        (11, 19, "0430"),
        (11, 20, "0420"),
        (11, 21, "0430"),
        (11, 22, "0420"),
    ]
    for x, y, seg in stem_bl:
        plot_grid(draw, x, y, [seg], bark)

    # Back-right stem (Stem BR)
    stem_br = [
        (19, 10, "0110"),
        (18, 11, "0310"),
        (18, 12, "0420"),
        (17, 13, "0420"),
        (17, 14, "0320"),
        (17, 15, "0530"),
        (17, 16, "0420"),
        (17, 17, "0320"),
        (17, 18, "0420"),
        (17, 19, "0430"),
        (17, 20, "0320"),
        (17, 21, "0420"),
        (17, 22, "0320"),
    ]
    for x, y, seg in stem_br:
        plot_grid(draw, x, y, [seg], bark)

    # Front-left outer stem (Stem FL)
    stem_fl = [
        (4, 20, "0210"),
        (5, 21, "0430"),
        (6, 22, "0530"),
    ]
    for x, y, seg in stem_fl:
        plot_grid(draw, x, y, [seg], bark)

    # Front-right outer stem (Stem FR)
    stem_fr = [
        (24, 19, "0210"),
        (23, 20, "0420"),
        (22, 21, "0420"),
        (21, 22, "0420"),
    ]
    for x, y, seg in stem_fr:
        plot_grid(draw, x, y, [seg], bark)

    # 3. Single low root crown (3/4 top cut-stool bowl + gnarled root front face)
    root_crown_rows = [
        ".04300432002311420.",  # y=23: all 4 stems converging onto the crown rim
        "..0443245532421320.",  # y=24: visible 3/4 top bowl & lit callus rim
        "..0432244313321210.",  # y=25: front crown lip rolling into root ridges
        "s043213432123211210s",  # y=26: flaring root buttresses
        "S032102321012210210S",  # y=27: deep bark clefts & flaring spurs
        "S020SS0320S0210S010S",  # y=28: root toes gripping into contact shadow
        ".sSSSSS00SSS00SSSSSs",  # y=29: frontmost root tips anchored in ground
    ]
    plot_grid(draw, 6, 23, root_crown_rows, wood_and_shadow)

    # 4. Four separate rounded tufts of bronze autumn leaves (3/4 top plane + clustered front face)
    # Back-left tuft (10x9 at x=5..14, y=2..10)
    tuft_bl = [
        "..00000...",
        ".04554300.",
        "0454454320",
        "0443443220",
        "0343234310",
        "0332132210",
        "0221221110",
        ".02111110.",
        "..000000..",
    ]
    plot_grid(draw, 5, 2, tuft_bl, bronze)

    # Back-right tuft (10x9 at x=17..26, y=1..9)
    tuft_br = [
        "...00000..",
        ".00454430.",
        "0455445320",
        "0443443320",
        "0343233210",
        "0332132210",
        "0221221110",
        ".02111110.",
        "..000000..",
    ]
    plot_grid(draw, 17, 1, tuft_br, bronze)

    # Front-left outer tuft (9x8 at x=1..9, y=12..19)
    tuft_fl = [
        "..00000..",
        ".0455430.",
        "045445320",
        "043343320",
        "034323210",
        "023212110",
        ".0211110.",
        "..00000..",
    ]
    plot_grid(draw, 1, 12, tuft_fl, bronze)

    # Front-right outer tuft (9x8 at x=22..30, y=11..18)
    tuft_fr = [
        "..00000..",
        ".0454430.",
        "045443320",
        "043343220",
        "034323210",
        "023212110",
        ".0211110.",
        "..00000..",
    ]
    plot_grid(draw, 22, 11, tuft_fr, bronze)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], allowed_rgb: set[tuple[int, int, int]]) -> None:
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
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite = draw_split_hazel_coppice()
    validate_sprite(sprite, (32, 32), allowed_rgb)

    out_path = os.path.join(out_dir, "fa-split-hazel-coppice.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()