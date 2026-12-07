import os
import random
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


def allowed_rgb_set() -> set[tuple[int, int, int]]:
    valid = set()
    for shades in PALETTE.values():
        for h in shades:
            r, g, b, _ = hex_to_rgba(h)
            valid.add((r, g, b))
    return valid


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], valid_rgbs: set[tuple[int, int, int]]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(f"RGB ({r}, {g}, {b}) at ({x}, {y}) is not in the locked palette")


def draw_salt_lick_cuttings() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Neutral grey-white mineral halite ramp (zero pink/rose tones)
    st0 = hex_to_rgba(PALETTE["steel"][0])      # #1c1c2c - shaded/bottom rock outline & deep crevice
    st1 = hex_to_rgba(PALETTE["steel"][1])      # #30303f - upper/left rock outline & core contact shadow
    st2 = hex_to_rgba(PALETTE["steel"][2])      # #484a58 - deep pocket shadow & soft contact shadow outer edge
    st3 = hex_to_rgba(PALETTE["steel"][3])      # #646874 - dark shaded right-facing crystal facet
    st4 = hex_to_rgba(PALETTE["steel"][4])      # #848a92 - mid-grey broken crystal facet
    st5 = hex_to_rgba(PALETTE["steel"][5])      # #a8aeb0 - light mineral grey facet
    st6 = hex_to_rgba(PALETTE["steel"][6])      # #cdd2d0 - pale grey-white rock salt face / cut face base
    cw4 = hex_to_rgba(PALETTE["coolwhite"][4])  # #dde2e8 - bright grey-white crystal facet / cut face upper-left
    cw5 = hex_to_rgba(PALETTE["coolwhite"][5])  # #eef2f2 - bright white halite cleavage plane / specular glint
    wh6 = hex_to_rgba(PALETTE["white"][6])      # #fcfaf4 - sharp crystal ridge & saw-cut edge highlight

    # 1. Opaque soft contact shadow beneath the stepped heap
    draw.line([(4, 14), (27, 14)], fill=st1)
    draw.line([(7, 15), (9, 15)], fill=st1)
    draw.point([(2, 13), (29, 13), (3, 14), (12, 14), (28, 14), (6, 15), (10, 15)], fill=st2)

    # 2. Block A (Back-center elevated rough rock-salt block with jagged edges & vertical crystal facets)
    draw.polygon(
        [
            (9, 1), (12, 1), (13, 2), (16, 2), (17, 3), (18, 3),
            (19, 4), (19, 9), (12, 10), (6, 8), (6, 3), (7, 2), (8, 2),
        ],
        fill=st5,
    )
    # Jagged stepped top crystal cleavage facets
    draw.polygon([(7, 3), (9, 2), (12, 2), (12, 4), (7, 4)], fill=cw5)
    draw.rectangle([13, 3, 17, 4], fill=cw4)
    draw.point([(9, 2), (10, 2), (8, 3), (11, 4)], fill=wh6)
    draw.point([(7, 4), (9, 4)], fill=cw4)
    draw.point([(12, 3), (13, 4), (17, 3), (18, 4)], fill=st5)

    # Front & central V-gap broken crystal facets on Block A
    draw.rectangle([7, 5, 11, 6], fill=st6)
    draw.point([(8, 5), (12, 5)], fill=st5)
    draw.rectangle([12, 5, 13, 10], fill=st4)
    # Sharp vertical halite crystal pillar catching top-left light in the middle gap
    draw.line([(14, 5), (14, 6)], fill=cw4)
    draw.line([(14, 7), (14, 8)], fill=st6)
    draw.point([(14, 9)], fill=st5)
    draw.line([(15, 5), (15, 7)], fill=st6)
    draw.line([(15, 8), (15, 9)], fill=st5)
    # Shaded right-facing facets of Block A
    draw.rectangle([16, 5, 18, 6], fill=st4)
    draw.rectangle([16, 7, 17, 9], fill=st3)
    draw.point([(18, 5), (18, 6), (16, 9), (16, 10)], fill=st2)

    # Selective outline of Block A
    draw.line([(9, 1), (12, 1)], fill=st1)
    draw.point([(7, 2), (8, 2), (17, 3), (18, 3)], fill=st1)
    draw.line([(13, 2), (16, 2)], fill=st1)
    draw.line([(6, 3), (6, 5)], fill=st1)
    draw.line([(19, 4), (19, 5)], fill=st0)

    # 3. Block C (Front-left squat rough rock-salt block with jagged crags & protruding cubic crystal tooth)
    draw.polygon(
        [
            (9, 5), (11, 5), (12, 6), (13, 7), (13, 12), (12, 12), (11, 13),
            (10, 13), (9, 14), (7, 14), (6, 13), (3, 13), (2, 12), (1, 11),
            (1, 8), (2, 7), (3, 6), (8, 6),
        ],
        fill=st5,
    )
    # Stepped crystalline top planes of Block C
    draw.rectangle([9, 6, 11, 7], fill=cw5)
    draw.point([(9, 6), (10, 6)], fill=wh6)
    draw.point([(11, 6), (10, 7), (11, 7), (12, 7)], fill=cw4)

    draw.rectangle([3, 7, 7, 8], fill=cw4)
    draw.line([(4, 7), (6, 7)], fill=cw5)
    draw.point([(4, 7), (5, 7)], fill=wh6)
    draw.line([(2, 8), (3, 8)], fill=cw4)
    draw.point([(8, 7), (8, 8)], fill=st5)  # 1px fracture step between top crystal tables
    draw.line([(9, 8), (10, 8)], fill=cw4)
    draw.point([(11, 8)], fill=st6)
    draw.point([(12, 8)], fill=st4)

    # Broken angular crystal facets across Block C's front & right side
    draw.rectangle([2, 9, 3, 10], fill=st6)
    draw.point([(2, 9)], fill=cw4)
    draw.line([(2, 11), (3, 11)], fill=st5)
    draw.point([(3, 12)], fill=st5)

    draw.rectangle([4, 9, 6, 10], fill=st5)
    draw.point([(4, 9), (4, 10)], fill=st6)
    draw.rectangle([4, 11, 6, 12], fill=st4)
    draw.point([(6, 12)], fill=st3)

    # Protruding central cubic crystal tooth (sharp vertical highlight edge & 90-degree facet turn)
    draw.point([(7, 8), (7, 9)], fill=wh6)
    draw.point([(7, 10)], fill=cw5)
    draw.point([(7, 11)], fill=cw4)
    draw.point([(7, 12)], fill=st6)
    draw.point([(7, 13)], fill=st5)

    draw.rectangle([8, 9, 9, 11], fill=st6)
    draw.point([(8, 9)], fill=cw4)
    draw.point([(9, 11)], fill=st5)
    draw.line([(8, 12), (9, 12)], fill=st5)
    draw.point([(8, 13)], fill=st4)
    draw.point([(9, 13)], fill=st3)

    draw.line([(10, 9), (10, 10)], fill=st4)
    draw.line([(10, 11), (10, 12)], fill=st3)

    draw.line([(11, 9), (11, 11)], fill=st3)
    draw.point([(11, 9)], fill=st4)
    draw.line([(12, 9), (12, 11)], fill=st2)
    draw.point([(12, 9)], fill=st3)
    draw.point([(11, 12)], fill=st2)

    # Selective outline of Block C
    draw.line([(9, 5), (11, 5)], fill=st1)
    draw.line([(3, 6), (8, 6)], fill=st1)
    draw.point([(12, 6), (2, 7)], fill=st1)
    draw.line([(1, 8), (1, 9)], fill=st1)
    draw.line([(1, 10), (1, 11)], fill=st0)
    draw.point([(2, 12), (12, 12)], fill=st0)
    draw.line([(3, 13), (6, 13)], fill=st0)
    draw.line([(7, 14), (9, 14)], fill=st0)
    draw.line([(10, 13), (11, 13)], fill=st0)
    draw.line([(13, 7), (13, 12)], fill=st0)

    # 4. Block B (Front-right rock-salt block: rough jagged back/right, ONE cleanly sawn cut smooth front face)
    draw.polygon(
        [
            (20, 4), (23, 4), (24, 5), (27, 5), (28, 6), (29, 7),
            (30, 8), (30, 10), (29, 11), (29, 12), (28, 13),
            (17, 13), (17, 6), (18, 5), (19, 5),
        ],
        fill=st4,
    )
    # Rough uncut crystalline back-top plane
    draw.line([(20, 5), (22, 5)], fill=cw5)
    draw.point([(21, 5)], fill=wh6)
    draw.point([(23, 5)], fill=cw4)
    draw.line([(18, 6), (21, 6)], fill=cw4)
    draw.point([(19, 6), (23, 6)], fill=cw5)
    draw.point([(22, 6)], fill=st5)
    draw.line([(24, 6), (25, 6)], fill=cw4)
    draw.point([(26, 6)], fill=st6)
    draw.point([(27, 6)], fill=st5)

    # Rough jagged broken right side wall
    draw.point([(27, 7)], fill=st5)
    draw.point([(28, 7), (27, 8), (27, 9)], fill=st4)
    draw.rectangle([28, 8, 29, 9], fill=st3)
    draw.point([(27, 10), (27, 11)], fill=st3)
    draw.rectangle([28, 10, 29, 10], fill=st2)
    draw.point([(29, 9), (28, 11), (27, 12), (28, 12)], fill=st2)

    # Razor-straight horizontal top saw-cut bevel ridge (x=18..26, y=7)
    draw.line([(18, 7), (22, 7)], fill=wh6)
    draw.line([(23, 7), (25, 7)], fill=cw5)
    draw.point([(26, 7)], fill=cw4)

    # Flat sawn smooth front face (x=18..26, y=8..12) with smooth planar gradient & diagonal glassy sheen
    draw.rectangle([18, 8, 26, 12], fill=st6)
    draw.polygon([(18, 8), (22, 8), (18, 12)], fill=cw4)
    draw.polygon([(26, 9), (26, 12), (23, 12)], fill=st5)
    draw.point([(26, 12)], fill=st4)
    draw.line([(21, 8), (18, 11)], fill=cw5)
    draw.line([(20, 8), (18, 10)], fill=wh6)
    draw.line([(25, 8), (23, 10)], fill=cw5)
    draw.line([(22, 11), (21, 12)], fill=cw4)

    # Selective outline of Block B (straight geometric cut left/bottom edges vs jagged rough back/right)
    draw.line([(20, 4), (23, 4)], fill=st1)
    draw.point([(18, 5), (19, 5), (17, 6), (28, 6)], fill=st1)
    draw.line([(24, 5), (27, 5)], fill=st1)
    draw.line([(17, 7), (17, 13)], fill=st0)
    draw.line([(17, 13), (28, 13)], fill=st0)
    draw.point([(29, 7)], fill=st0)
    draw.line([(30, 8), (30, 10)], fill=st0)
    draw.line([(29, 11), (29, 12)], fill=st0)

    # 5. Small broken cubic rock-salt cutting nestled in the foreground gap (x=14..16, y=10..13)
    draw.line([(14, 10), (15, 10)], fill=st1)
    draw.point([(16, 10)], fill=st2)
    draw.point([(14, 11)], fill=cw5)
    draw.point([(15, 11)], fill=cw4)
    draw.point([(16, 11)], fill=st4)
    draw.point([(14, 12)], fill=st6)
    draw.point([(15, 12)], fill=st5)
    draw.point([(16, 12)], fill=st3)
    draw.line([(14, 13), (16, 13)], fill=st0)
    draw.line([(12, 13), (13, 13)], fill=st1)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    valid_rgbs = allowed_rgb_set()
    sprite = draw_salt_lick_cuttings()
    validate_sprite(sprite, (32, 16), valid_rgbs)
    sprite.save(os.path.join(out_dir, "fa-salt-lick-cuttings.png"), format="PNG")


if __name__ == "__main__":
    main()