import os
import sys
from PIL import Image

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


def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [(*hex_to_rgb(c), 255) for c in colors]
    for ramp, colors in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for colors in PALETTE.values() for c in colors
}


def set_px(px, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hspan(px, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        set_px(px, x, y, color)


def vspan(px, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        set_px(px, x, y, color)


def rect_fill(px, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(px, x, y, color)


def draw_alchemist_drum_carrier() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    cha = PAL_RGBA["cha"]
    cedar = PAL_RGBA["cedar"]
    wood = PAL_RGBA["wood"]
    darkwood = PAL_RGBA["darkwood"]
    asphalt = PAL_RGBA["asphalt"]
    yellow = PAL_RGBA["yellow"]
    glass = PAL_RGBA["glass"]
    coolwhite = PAL_RGBA["coolwhite"]
    straw = PAL_RGBA["straw"]
    red = PAL_RGBA["red"]
    green = PAL_RGBA["green"]
    blue = PAL_RGBA["blue"]

    # 1. Soft opaque contact shadow on the ground beneath drum, skids, and front strap
    hspan(px, 5, 25, 27, asphalt[1])
    hspan(px, 5, 25, 28, asphalt[1])
    hspan(px, 6, 24, 26, asphalt[0])
    hspan(px, 7, 23, 27, asphalt[0])
    hspan(px, 9, 21, 28, asphalt[0])

    # 2. Two flat wooden skids cradling the horizontal round drum
    # Left skid (x=6..10, y=25..28)
    rect_fill(px, 6, 25, 10, 28, wood[0])
    set_px(px, 7, 26, wood[5])
    set_px(px, 8, 26, wood[5])
    set_px(px, 9, 26, wood[4])
    set_px(px, 7, 27, wood[3])
    set_px(px, 8, 27, wood[3])
    set_px(px, 9, 27, wood[2])

    # Right skid (x=20..24, y=25..28)
    rect_fill(px, 20, 25, 24, 28, wood[0])
    set_px(px, 21, 26, wood[4])
    set_px(px, 22, 26, wood[3])
    set_px(px, 23, 26, wood[3])
    set_px(px, 21, 27, wood[2])
    set_px(px, 22, 27, wood[1])
    set_px(px, 23, 27, wood[1])

    # 3. Open hinged half-cylinder leather drum lid (x=8..25, y=1..9)
    hspan(px, 10, 23, 1, cha[0])
    hspan(px, 9, 24, 2, cha[0])
    rect_fill(px, 8, 3, 25, 9, cha[0])

    # Lid exterior top edge & stitched leather inner rim
    hspan(px, 10, 15, 2, cha[6])
    hspan(px, 16, 20, 2, cha[5])
    hspan(px, 21, 23, 2, cha[4])

    hspan(px, 9, 14, 3, cha[5])
    hspan(px, 15, 20, 3, cha[4])
    hspan(px, 21, 24, 3, cha[3])
    set_px(px, 11, 3, cha[7])
    set_px(px, 14, 3, cha[6])
    set_px(px, 19, 3, cha[6])
    set_px(px, 22, 3, cha[5])

    # Left & right curved lid walls
    vspan(px, 9, 4, 5, cha[5])
    vspan(px, 9, 6, 8, cha[4])
    vspan(px, 24, 4, 5, cha[3])
    vspan(px, 24, 6, 8, cha[2])

    # Concave dark suede lid underside lining
    rect_fill(px, 10, 4, 23, 7, darkwood[1])
    hspan(px, 10, 12, 4, darkwood[2])
    set_px(px, 10, 5, darkwood[2])
    hspan(px, 10, 23, 8, darkwood[0])

    # Brass latch catch at top-center of open lid
    hspan(px, 15, 17, 1, yellow[0])
    set_px(px, 15, 2, yellow[5])
    set_px(px, 16, 2, yellow[4])
    set_px(px, 17, 2, yellow[2])
    set_px(px, 15, 3, yellow[3])
    set_px(px, 16, 3, yellow[0])
    set_px(px, 17, 3, yellow[1])

    # 4. Main horizontal cylindrical leather drum body (lying on its side)
    hspan(px, 6, 24, 9, cha[0])
    hspan(px, 6, 24, 10, cha[0])
    rect_fill(px, 5, 11, 25, 22, cha[0])
    hspan(px, 5, 24, 23, cha[0])
    hspan(px, 5, 24, 24, cha[0])
    hspan(px, 5, 23, 25, cha[0])

    # Right circular drum-head curved hoop rim
    set_px(px, 23, 10, cha[3])
    vspan(px, 24, 11, 15, cha[3])
    vspan(px, 24, 16, 19, cha[2])
    vspan(px, 24, 20, 22, cha[1])
    set_px(px, 23, 23, cha[1])

    # Front curved cylindrical wall shading (top-left lit -> dark round underbelly)
    # y=15 rolled front leather lip of the open lower drum
    hspan(px, 9, 15, 15, cha[6])
    hspan(px, 16, 21, 15, cha[5])
    hspan(px, 22, 23, 15, cha[4])
    set_px(px, 10, 15, cha[7])
    set_px(px, 13, 15, cha[7])
    set_px(px, 19, 15, cha[6])
    set_px(px, 22, 15, cha[5])

    # y=16 lip seam
    hspan(px, 9, 17, 16, cha[4])
    hspan(px, 18, 22, 16, cha[3])
    set_px(px, 23, 16, cha[2])

    # y=17..18 upper-front cylinder highlight ridge
    for y in (17, 18):
        hspan(px, 9, 16, y, cha[5])
        hspan(px, 17, 21, y, cha[4])
        hspan(px, 22, 23, y, cha[3])

    # y=19..20 mid leather drum belly
    for y in (19, 20):
        hspan(px, 9, 15, y, cha[4])
        hspan(px, 16, 21, y, cha[3])
        hspan(px, 22, 23, y, cha[2])

    # y=21..22 lower curving drum belly
    for y in (21, 22):
        hspan(px, 9, 14, y, cha[3])
        hspan(px, 15, 21, y, cha[2])
        hspan(px, 22, 23, y, cha[1])

    # y=23..24 deep cylindrical underbelly shadow
    hspan(px, 9, 15, 23, cha[2])
    hspan(px, 16, 23, 23, cha[1])
    hspan(px, 8, 23, 24, cha[1])

    # 5. Open 3/4 top interior slot cavity (x=9..23, y=9..14)
    rect_fill(px, 9, 9, 23, 14, darkwood[0])
    hspan(px, 9, 23, 9, darkwood[1])

    # Two interior slot dividers separating the 3 bottle slots (x=13 and x=19)
    vspan(px, 13, 9, 10, cedar[5])
    vspan(px, 13, 11, 12, cedar[4])
    vspan(px, 13, 13, 14, wood[4])

    vspan(px, 19, 9, 10, cedar[4])
    vspan(px, 19, 11, 12, cedar[3])
    vspan(px, 19, 13, 14, wood[3])

    # 6. Left oval circular drum-head end-cap (x=3..8, y=9..25) showing round cross-section
    hspan(px, 5, 7, 9, cha[0])

    set_px(px, 4, 10, cha[0])
    set_px(px, 5, 10, cha[6])
    set_px(px, 6, 10, cha[6])
    set_px(px, 7, 10, cha[5])
    set_px(px, 8, 10, cha[1])

    set_px(px, 3, 11, cha[0])
    set_px(px, 4, 11, cha[6])
    set_px(px, 5, 11, cedar[5])
    set_px(px, 6, 11, cedar[5])
    set_px(px, 7, 11, cha[5])
    set_px(px, 8, 11, cha[1])

    for y in range(12, 16):
        set_px(px, 3, y, cha[0])
        set_px(px, 4, y, cha[6])
        set_px(px, 5, y, cedar[5])
        set_px(px, 6, y, cedar[4])
        set_px(px, 7, y, cedar[4])
        set_px(px, 8, y, cha[4])
    set_px(px, 9, 15, cha[2])

    for y in range(16, 21):
        set_px(px, 3, y, cha[0])
        set_px(px, 4, y, cha[5])
        set_px(px, 5, y, cedar[4])
        set_px(px, 6, y, cedar[3])
        set_px(px, 7, y, cedar[3])
        set_px(px, 8, y, cha[3])
        set_px(px, 9, y, cha[1])

    for y in (21, 22):
        set_px(px, 3, y, cha[0])
        set_px(px, 4, y, cha[4])
        set_px(px, 5, y, cedar[3])
        set_px(px, 6, y, cedar[3])
        set_px(px, 7, y, cedar[2])
        set_px(px, 8, y, cha[2])
        set_px(px, 9, y, cha[1])

    set_px(px, 4, 23, cha[0])
    set_px(px, 5, 23, cha[3])
    set_px(px, 6, 23, cedar[2])
    set_px(px, 7, 23, cedar[2])
    set_px(px, 8, 23, cha[1])

    set_px(px, 4, 24, cha[0])
    hspan(px, 5, 7, 24, cha[2])
    set_px(px, 8, 24, cha[1])

    hspan(px, 5, 7, 25, cha[0])

    # 7. Three glass potion bottles standing upright in divided slots
    # Slot 1 (Left, x=10..12, y=6..14): Ruby Red potion bottle
    set_px(px, 11, 6, straw[4])
    set_px(px, 10, 7, glass[6])
    set_px(px, 11, 7, glass[5])
    set_px(px, 12, 7, glass[3])
    set_px(px, 11, 8, glass[5])
    set_px(px, 10, 9, coolwhite[5])
    set_px(px, 11, 9, red[5])
    set_px(px, 12, 9, glass[3])
    for y in range(10, 14):
        set_px(px, 10, y, red[4])
        set_px(px, 11, y, red[3])
        set_px(px, 12, y, red[1])
    set_px(px, 10, 10, red[5])
    set_px(px, 10, 14, red[2])
    set_px(px, 11, 14, red[1])
    set_px(px, 12, 14, red[0])

    # Slot 2 (Center, x=15..17, y=5..14): Tall Emerald Green potion flask
    set_px(px, 16, 5, straw[4])
    set_px(px, 15, 6, glass[6])
    set_px(px, 16, 6, glass[5])
    set_px(px, 17, 6, glass[3])
    set_px(px, 16, 7, glass[5])
    set_px(px, 15, 8, coolwhite[5])
    set_px(px, 16, 8, glass[5])
    set_px(px, 17, 8, glass[3])
    set_px(px, 15, 9, green[5])
    set_px(px, 16, 9, green[5])
    set_px(px, 17, 9, green[3])
    for y in range(10, 14):
        set_px(px, 15, y, green[4])
        set_px(px, 16, y, green[3])
        set_px(px, 17, y, green[1])
    set_px(px, 15, 14, green[2])
    set_px(px, 16, 14, green[1])
    set_px(px, 17, 14, green[0])

    # Slot 3 (Right, x=20..22, y=7..14): Stout Sapphire Blue potion bottle
    set_px(px, 21, 7, straw[4])
    set_px(px, 20, 8, glass[6])
    set_px(px, 21, 8, glass[5])
    set_px(px, 22, 8, glass[3])
    set_px(px, 21, 9, glass[5])
    set_px(px, 20, 10, coolwhite[5])
    set_px(px, 21, 10, blue[5])
    set_px(px, 22, 10, glass[3])
    for y in range(11, 14):
        set_px(px, 20, y, blue[4])
        set_px(px, 21, y, blue[3])
        set_px(px, 22, y, blue[1])
    set_px(px, 20, 14, blue[2])
    set_px(px, 21, 14, blue[1])
    set_px(px, 22, 14, blue[0])

    # 8. Vertical leather cinch strap & broad brass buckle on front cylinder face
    for y in (16, 17):
        set_px(px, 15, y, wood[4])
        set_px(px, 16, y, wood[3])
        set_px(px, 17, y, wood[1])
    for y in (23, 24):
        set_px(px, 15, y, wood[3])
        set_px(px, 16, y, wood[2])
        set_px(px, 17, y, wood[1])
    set_px(px, 16, 23, wood[0])
    hspan(px, 15, 17, 25, wood[0])

    # Relief shadow under brass buckle corners
    set_px(px, 14, 23, cha[0])
    set_px(px, 18, 23, cha[0])

    # Brass buckle frame & central pin (x=14..18, y=18..22)
    set_px(px, 14, 18, yellow[5])
    set_px(px, 15, 18, yellow[4])
    set_px(px, 16, 18, yellow[4])
    set_px(px, 17, 18, yellow[3])
    set_px(px, 18, 18, yellow[2])

    set_px(px, 14, 19, yellow[4])
    set_px(px, 15, 19, wood[1])
    set_px(px, 16, 19, yellow[5])
    set_px(px, 17, 19, wood[1])
    set_px(px, 18, 19, yellow[2])

    set_px(px, 14, 20, yellow[4])
    set_px(px, 15, 20, wood[2])
    set_px(px, 16, 20, yellow[3])
    set_px(px, 17, 20, wood[1])
    set_px(px, 18, 20, yellow[2])

    set_px(px, 14, 21, yellow[3])
    set_px(px, 15, 21, wood[2])
    set_px(px, 16, 21, wood[2])
    set_px(px, 17, 21, wood[1])
    set_px(px, 18, 21, yellow[1])

    set_px(px, 14, 22, yellow[3])
    set_px(px, 15, 22, yellow[2])
    set_px(px, 16, 22, yellow[2])
    set_px(px, 17, 22, yellow[1])
    set_px(px, 18, 22, yellow[1])

    # 9. Side brass D-rings & draped tan leather shoulder strap
    # Left brass D-ring mounted at center of left circular drum-head
    set_px(px, 5, 17, cha[1])
    set_px(px, 5, 18, yellow[5])
    set_px(px, 6, 18, yellow[3])
    set_px(px, 5, 19, yellow[3])
    set_px(px, 6, 19, yellow[1])

    # Right brass D-ring mounted at right drum end
    set_px(px, 25, 17, yellow[4])
    set_px(px, 26, 17, yellow[3])
    set_px(px, 27, 17, yellow[0])
    set_px(px, 25, 18, yellow[2])
    set_px(px, 26, 18, yellow[1])
    set_px(px, 27, 18, yellow[0])

    # Left shoulder strap drop (from left D-ring down onto foreground floor)
    set_px(px, 3, 20, cedar[0])
    set_px(px, 4, 20, cedar[5])
    set_px(px, 5, 20, cedar[3])
    set_px(px, 6, 20, cedar[0])

    set_px(px, 2, 21, cedar[0])
    set_px(px, 3, 21, cedar[5])
    set_px(px, 4, 21, cedar[3])
    set_px(px, 5, 21, cedar[0])

    for y in range(22, 26):
        set_px(px, 1, y, cedar[0])
        set_px(px, 2, y, cedar[5])
        set_px(px, 3, y, cedar[3])
        set_px(px, 4, y, cedar[0])

    set_px(px, 1, 26, cedar[0])
    set_px(px, 2, 26, cedar[5])
    set_px(px, 3, 26, cedar[4])
    set_px(px, 4, 26, cedar[0])

    set_px(px, 2, 27, cedar[0])
    set_px(px, 3, 27, cedar[5])
    set_px(px, 4, 27, cedar[4])
    set_px(px, 5, 27, cedar[0])

    set_px(px, 3, 28, cedar[0])
    set_px(px, 4, 28, cedar[5])
    set_px(px, 5, 28, cedar[4])
    hspan(px, 11, 19, 28, cedar[0])

    # Foreground slack strap resting across the ground in front of skids
    set_px(px, 4, 29, cedar[0])
    hspan(px, 5, 15, 29, cedar[5])
    hspan(px, 16, 25, 29, cedar[4])
    set_px(px, 26, 29, cedar[3])
    set_px(px, 27, 29, cedar[0])
    hspan(px, 5, 26, 30, cedar[0])

    # Right open hanging strap loop curving up to right D-ring
    set_px(px, 25, 28, cedar[0])
    set_px(px, 26, 28, cedar[4])
    set_px(px, 27, 28, cedar[3])
    set_px(px, 28, 28, cedar[0])

    set_px(px, 26, 27, cedar[0])
    set_px(px, 27, 27, cedar[4])
    set_px(px, 28, 27, cedar[2])
    set_px(px, 29, 27, cedar[0])

    set_px(px, 27, 26, cedar[0])
    set_px(px, 28, 26, cedar[4])
    set_px(px, 29, 26, cedar[2])
    set_px(px, 30, 26, cedar[0])

    for y in range(21, 26):
        set_px(px, 27, y, cedar[0])
        set_px(px, 28, y, cedar[4])
        set_px(px, 29, y, cedar[2])
        set_px(px, 30, y, cedar[0])

    # Small brass adjuster slide buckle on the right strap loop
    set_px(px, 28, 23, yellow[4])
    set_px(px, 29, 23, yellow[2])

    set_px(px, 26, 20, cedar[0])
    set_px(px, 27, 20, cedar[4])
    set_px(px, 28, 20, cedar[2])
    set_px(px, 29, 20, cedar[0])

    set_px(px, 26, 19, cedar[4])
    set_px(px, 27, 19, cedar[2])
    set_px(px, 28, 19, cedar[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_alchemist_drum_carrier()
    validate_sprite(sprite, (32, 32))

    out_path = os.path.join(out_dir, "fa-alchemist-drum-carrier.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()