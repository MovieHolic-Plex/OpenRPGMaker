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
for ramp_colors in PALETTE.values():
    for hex_c in ramp_colors:
        ALLOWED_RGB.add(hex_to_rgba(hex_c)[:3])


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def verify_sprite(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(
                    f"{name}: Invalid alpha {a} at ({x},{y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: Color {(r,g,b)} at ({x},{y}) not in palette"
                )


def draw_skate(px, y_top):
    """
    Draws a single long narrow wooden skate lying horizontally (3/4 top-down view)
    with a bright curled steel runner underneath and two red russet foot strap loops on top.
    Sole length = 12px (x=2..13), Sole height = 3px (3-4x longer than wide).
    Plus curled steel blade extending to x=14..15 (total width 14px).
    """
    y0 = y_top  # Top strap arch / top sole outline
    y1 = y_top + 1  # Wooden sole top face (3/4 top plane)
    y2 = y_top + 2  # Wooden sole front edge / side face
    y3 = y_top + 3  # Steel runner blade + contact shadow

    # 1. Contact shadow beneath heel and blade
    for x in range(2, 15):
        px[x, y3] = c("asphalt", 0)
    px[1, y2] = c("asphalt", 0)

    # 2. Steel runner blade (underneath the wooden sole, curling up at the right toe)
    # Main straight runner under sole (x=3..13)
    px[2, y3] = c("steel", 1)  # heel mount shadow
    px[3, y3] = c("steel", 3)
    px[4, y3] = c("steel", 5)
    px[5, y3] = c("steel", 6)  # bright steel glint
    px[6, y3] = c("steel", 5)
    px[7, y3] = c("steel", 4)
    px[8, y3] = c("steel", 5)
    px[9, y3] = c("steel", 6)  # bright steel glint
    px[10, y3] = c("steel", 5)
    px[11, y3] = c("steel", 5)
    px[12, y3] = c("steel", 6)
    px[13, y3] = c("steel", 4)  # curve base

    # Prow / toe curl curving upward at x=14, 15
    px[14, y3] = c("steel", 1)  # curl bottom outline
    px[14, y2] = c("steel", 6)  # bright curl rising
    px[15, y2] = c("steel", 2)  # curl outer edge
    px[14, y1] = c("steel", 6)  # bright curl tip
    px[15, y1] = c("steel", 5)  # curl tip highlight
    px[14, y0] = c("steel", 3)  # curl top finial

    # 3. Long narrow wooden sole (x=2..13, 12px long x 3px tall)
    # Top outline / back edge at y0
    px[2, y0] = c("wood", 0)
    for x in range(3, 12):
        px[x, y0] = c("wood", 1)
    px[12, y0] = c("wood", 0)

    # Top face of wooden sole at y1 (lit from top-left)
    px[2, y1] = c("wood", 1)  # heel left edge
    px[3, y1] = c("wood", 6)  # top-left bright wood highlight
    px[4, y1] = c("wood", 5)
    px[5, y1] = c("wood", 5)
    px[6, y1] = c("wood", 5)
    px[7, y1] = c("wood", 5)
    px[8, y1] = c("wood", 4)
    px[9, y1] = c("wood", 5)
    px[10, y1] = c("wood", 4)
    px[11, y1] = c("wood", 5)
    px[12, y1] = c("wood", 4)  # tapered toe top
    px[13, y1] = c("wood", 1)  # toe front outline

    # Front depth face of wooden sole at y2 (darker for 3/4 depth)
    px[2, y2] = c("wood", 0)  # heel corner
    px[3, y2] = c("wood", 3)
    px[4, y2] = c("wood", 2)
    px[5, y2] = c("wood", 3)
    px[6, y2] = c("wood", 3)
    px[7, y2] = c("wood", 2)
    px[8, y2] = c("wood", 2)
    px[9, y2] = c("wood", 3)
    px[10, y2] = c("wood", 2)
    px[11, y2] = c("wood", 2)
    px[12, y2] = c("wood", 1)
    px[13, y2] = c("wood", 0)  # toe tip shadow

    # 4. Russet/red leather foot strap loops arching over the wooden sole
    # Rear heel strap loop (x=4..5)
    px[4, y0] = c("red", 3)  # arch top-left
    px[5, y0] = c("red", 2)  # arch top-right
    px[4, y1] = c("red", 4)  # strap top highlight over wood
    px[5, y1] = c("wood", 2)  # dark opening inside strap loop
    px[4, y2] = c("red", 1)  # strap anchored to front edge of sole

    # Front instep strap loop (x=8..10)
    px[8, y0] = c("red", 2)
    px[9, y0] = c("red", 4)  # bright strap loop crest
    px[10, y0] = c("red", 1)
    px[8, y1] = c("red", 4)  # front wall of loop
    px[9, y1] = c("wood", 1)  # hollow foot opening under strap arch
    px[10, y1] = c("red", 2)  # rear wall of loop
    px[8, y2] = c("red", 1)  # strap buckle/anchor on sole side
    px[10, y2] = c("red", 0)  # dark strap anchor outline


def make_fa_winter_ice_skates():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

    # Two clearly separated parallel long narrow skates sitting side by side:
    # Upper skate (rows 2..5)
    draw_skate(px, y_top=2)

    # Lower skate (rows 9..12), leaving rows 6..8 transparent between them
    # so they never merge into a blocky book shape.
    draw_skate(px, y_top=9)

    return img


def main():
    if len(sys.argv) < 2:
        out_dir = "."
    else:
        out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-winter-ice-skates": make_fa_winter_ice_skates(),
    }

    for name, img in sprites.items():
        verify_sprite(img, name)
        img.save(os.path.join(out_dir, f"{name}.png"))


if __name__ == "__main__":
    main()