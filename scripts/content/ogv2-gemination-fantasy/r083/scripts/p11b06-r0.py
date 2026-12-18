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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def fill_rect(px, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = color


def draw_soap_square(px, x0, y0):
    g = RAMP["glass"]
    cw = RAMP["coolwhite"]

    # Outer material-matched dark blue outline
    for x in range(x0, x0 + 5):
        px[x, y0] = g[1]
        px[x, y0 + 4] = g[0] if x >= x0 + 2 else g[1]
    for y in range(y0 + 1, y0 + 4):
        px[x0, y] = g[1]
        px[x0 + 4, y] = g[0] if y >= y0 + 2 else g[1]

    # Top plane (2 rows, top-left lit)
    px[x0 + 1, y0 + 1] = cw[5]
    px[x0 + 2, y0 + 1] = g[6]
    px[x0 + 3, y0 + 1] = g[5]

    px[x0 + 1, y0 + 2] = g[6]
    px[x0 + 2, y0 + 2] = g[6]
    px[x0 + 3, y0 + 2] = g[5]

    # Front face (1 row, shaded right)
    px[x0 + 1, y0 + 3] = g[4]
    px[x0 + 2, y0 + 3] = g[4]
    px[x0 + 3, y0 + 3] = g[3]


def draw_saltwater_soap_loaf():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    dwood = RAMP["darkwood"]
    glass = RAMP["glass"]
    cwhite = RAMP["coolwhite"]
    white = RAMP["white"]
    steel = RAMP["steel"]
    brick = RAMP["brick"]

    # 1. Soft opaque contact shadow beneath and to the right of the wooden board
    fill_rect(px, 2, 15, 29, 15, dwood[0])
    px[30, 14] = dwood[0]
    fill_rect(px, 31, 7, 31, 13, dwood[0])

    # 2. Wooden oak cutting board (x=0..30, y=5..14, 1px chamfered corners)
    fill_rect(px, 1, 5, 29, 5, wood[1])
    fill_rect(px, 1, 14, 29, 14, wood[0])
    fill_rect(px, 0, 6, 0, 13, wood[1])
    fill_rect(px, 30, 6, 30, 13, wood[0])

    # Board top surface (y=6..11)
    fill_rect(px, 1, 6, 29, 11, cedar[4])
    fill_rect(px, 1, 6, 1, 11, cedar[5])
    fill_rect(px, 1, 11, 22, 11, cedar[5])

    # Subtle oak wood grain lines on board top
    fill_rect(px, 18, 6, 29, 6, cedar[3])
    fill_rect(px, 24, 9, 29, 9, cedar[3])
    fill_rect(px, 19, 9, 20, 9, cedar[3])
    fill_rect(px, 27, 10, 29, 10, cedar[3])

    # Board front face thickness (y=12..13) with top-left to bottom-right shading
    fill_rect(px, 1, 12, 20, 12, wood[4])
    fill_rect(px, 21, 12, 29, 12, wood[3])
    fill_rect(px, 4, 12, 7, 12, cedar[3])
    fill_rect(px, 15, 12, 17, 12, wood[3])

    fill_rect(px, 1, 13, 17, 13, wood[3])
    fill_rect(px, 18, 13, 29, 13, wood[2])

    # Cast shadows from soap loaf and cut pieces onto the oak board top
    fill_rect(px, 3, 11, 17, 11, wood[3])
    fill_rect(px, 18, 7, 18, 10, wood[3])
    fill_rect(px, 19, 8, 20, 8, wood[3])
    fill_rect(px, 26, 9, 29, 9, wood[3])
    fill_rect(px, 26, 10, 26, 11, wood[3])

    # 3. Long pale blue saltwater soap loaf (x=2..17, y=3..10)
    fill_rect(px, 3, 3, 16, 3, glass[1])
    fill_rect(px, 2, 10, 10, 10, glass[1])
    fill_rect(px, 11, 10, 17, 10, glass[0])
    fill_rect(px, 2, 4, 2, 9, glass[1])
    fill_rect(px, 17, 4, 17, 6, glass[1])
    fill_rect(px, 17, 7, 17, 9, glass[0])

    # Soap loaf top plane (y=4..6, 3 rows)
    fill_rect(px, 3, 4, 9, 4, glass[6])
    fill_rect(px, 10, 4, 16, 4, glass[5])
    px[4, 4] = cwhite[5]
    px[7, 4] = cwhite[5]
    px[15, 4] = glass[6]

    fill_rect(px, 3, 5, 5, 5, glass[6])
    fill_rect(px, 6, 5, 16, 5, glass[5])
    px[8, 5] = glass[6]

    # Soap top-front ridge highlight (y=6)
    fill_rect(px, 3, 6, 7, 6, cwhite[5])
    fill_rect(px, 8, 6, 16, 6, glass[6])

    # Soap loaf front face (y=7..9, 3 rows)
    fill_rect(px, 3, 7, 5, 7, glass[5])
    fill_rect(px, 6, 7, 15, 7, glass[4])
    px[16, 7] = glass[3]

    fill_rect(px, 3, 8, 9, 8, glass[4])
    fill_rect(px, 10, 8, 15, 8, glass[3])
    px[16, 8] = glass[2]
    px[4, 8] = glass[5]
    px[6, 8] = glass[5]

    fill_rect(px, 3, 9, 4, 9, glass[4])
    fill_rect(px, 5, 9, 14, 9, glass[3])
    fill_rect(px, 15, 9, 16, 9, glass[2])

    # 4. Cut square soap pieces resting beside the loaf on the right half of the board
    draw_soap_square(px, 19, 3)
    draw_soap_square(px, 25, 4)
    draw_soap_square(px, 21, 7)

    # 5. Wire cutter U-bow frame pressing down across the soap loaf (x=8..14, y=0..12)
    # Back vertical steel arm
    fill_rect(px, 8, 1, 8, 3, steel[0])
    px[9, 1] = white[6]
    px[9, 2] = steel[4]
    px[9, 3] = steel[4]
    px[9, 4] = steel[3]

    # Top horizontal steel arch bar (leaving x=10..12, y=2 open inside the bow)
    fill_rect(px, 9, 0, 13, 0, steel[0])
    px[10, 1] = white[6]
    px[11, 1] = steel[6]
    px[12, 1] = steel[6]
    px[13, 1] = steel[5]

    # Front vertical steel arm
    fill_rect(px, 14, 1, 14, 3, steel[0])
    fill_rect(px, 13, 2, 13, 6, steel[5])
    px[13, 7] = steel[3]

    # Subtle shadow cast by the front cutter arm onto the soap slice
    px[14, 4] = glass[3]
    px[14, 5] = glass[3]
    px[14, 6] = glass[4]
    px[14, 7] = glass[2]

    # Taut gleaming cutting wire & dark cut kerf slicing down into the soap loaf
    px[10, 4] = white[6]
    px[10, 5] = glass[0]
    px[11, 5] = white[6]
    px[11, 6] = glass[0]
    px[12, 6] = white[6]
    px[12, 7] = glass[0]
    px[12, 8] = glass[1]

    # Front metal ferrule & turned hardwood grip handle
    px[13, 8] = steel[4]
    px[14, 8] = steel[1]

    fill_rect(px, 12, 9, 12, 11, brick[0])
    px[13, 9] = brick[5]
    px[13, 10] = brick[5]
    px[13, 11] = brick[4]
    fill_rect(px, 14, 9, 14, 11, brick[1])
    px[13, 12] = brick[0]

    return img


def validate_image(img, expected_size):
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-saltwater-soap-loaf"
    img = draw_saltwater_soap_loaf()
    validate_image(img, (32, 16))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()