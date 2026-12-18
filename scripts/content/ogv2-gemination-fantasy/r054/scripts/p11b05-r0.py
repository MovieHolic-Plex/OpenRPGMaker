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


def set_px(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hline(px, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        set_px(px, x, y, color)


def vline(px, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        set_px(px, x, y, color)


def rect(px, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            set_px(px, x, y, color)


def draw_felt_log_carrier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    red = RAMP["red"]
    maple = RAMP["maple"]
    aka = RAMP["aka"]
    white = RAMP["white"]
    cream = RAMP["cream"]
    cedar = RAMP["cedar"]
    wood = RAMP["wood"]
    asphalt = RAMP["asphalt"]
    pavement = RAMP["pavement"]

    # 1. Back loop handle lying flat behind the open carrier bag (y=1..5, x=10..22)
    hline(px, 12, 19, 1, red[0])
    set_px(px, 11, 2, red[0])
    hline(px, 12, 16, 2, red[4])
    hline(px, 17, 19, 2, red[3])
    set_px(px, 20, 2, red[0])
    set_px(px, 21, 2, pavement[0])

    set_px(px, 10, 3, red[0])
    set_px(px, 11, 3, red[4])
    set_px(px, 12, 3, red[3])
    hline(px, 13, 18, 3, red[0])
    set_px(px, 19, 3, red[3])
    set_px(px, 20, 3, red[2])
    set_px(px, 21, 3, red[0])
    set_px(px, 22, 3, pavement[0])

    for y in (4, 5):
        set_px(px, 10, y, red[0])
        set_px(px, 11, y, red[4] if y == 4 else red[3])
        set_px(px, 12, y, red[3] if y == 4 else red[2])
        set_px(px, 13, y, red[0])
        # x=14..17 stays transparent (0,0,0,0) inside the flat loop hole
        set_px(px, 18, y, red[0])
        set_px(px, 19, y, red[3] if y == 4 else red[2])
        set_px(px, 20, y, red[2] if y == 4 else red[1])
        set_px(px, 21, y, red[0])
        set_px(px, 22, y, pavement[0])

    # 2. Back rim and interior dark felt cavity of the open bag (y=6..16)
    hline(px, 6, 25, 6, red[0])
    set_px(px, 11, 6, red[2])
    set_px(px, 12, 6, red[1])
    set_px(px, 19, 6, red[1])
    set_px(px, 20, 6, maple[2])

    set_px(px, 5, 7, red[0])
    hline(px, 6, 10, 7, aka[6])
    hline(px, 11, 16, 7, red[4])
    hline(px, 17, 21, 7, red[3])
    hline(px, 22, 24, 7, maple[4])
    set_px(px, 25, 7, red[2])
    set_px(px, 26, 7, red[0])

    # Interior dark crimson felt cavity & upper side walls before logs are placed
    rect(px, 5, 8, 26, 16, maple[1])
    rect(px, 16, 8, 26, 16, maple[0])
    for y in range(8, 12):
        set_px(px, 5, y, red[0])
        set_px(px, 6, y, red[3])
        set_px(px, 25, y, maple[2])
        set_px(px, 26, y, red[2])
        set_px(px, 27, y, red[0])

    # 3. Three split birch logs lying lengthwise (left-to-right, staggered)

    # Log A: Back-top split birch log (x=3..24, y=8..10), curved white bark up, cut end on left
    hline(px, 4, 23, 8, wood[1])
    set_px(px, 3, 9, wood[0])
    set_px(px, 4, 9, cream[4])
    set_px(px, 5, 9, cedar[5])
    set_px(px, 6, 9, cedar[3])
    hline(px, 7, 14, 9, white[6])
    hline(px, 15, 20, 9, white[5])
    hline(px, 21, 23, 9, white[4])
    set_px(px, 24, 9, wood[1])
    # Asymmetrical birch bark lenticels on Log A
    set_px(px, 10, 9, wood[2])
    set_px(px, 11, 9, wood[2])
    set_px(px, 18, 9, white[0])

    set_px(px, 3, 10, wood[0])
    set_px(px, 4, 10, cedar[5])
    set_px(px, 5, 10, cedar[4])
    set_px(px, 6, 10, cedar[2])
    hline(px, 7, 14, 10, white[4])
    hline(px, 15, 20, 10, white[3])
    hline(px, 21, 23, 10, white[2])
    set_px(px, 24, 10, wood[1])
    set_px(px, 15, 10, white[0])
    set_px(px, 21, 10, wood[2])

    # Log B: Middle-left split birch log (x=2..24, y=11..15), cleaved pale wood plane facing up-front
    set_px(px, 3, 11, wood[0])
    hline(px, 4, 23, 11, cedar[0])
    set_px(px, 24, 11, wood[1])

    set_px(px, 2, 12, wood[0])
    set_px(px, 3, 12, cream[4])
    set_px(px, 4, 12, cedar[5])
    set_px(px, 5, 12, cedar[3])
    hline(px, 6, 13, 12, cream[6])
    hline(px, 14, 19, 12, cream[5])
    hline(px, 20, 22, 12, cream[4])
    set_px(px, 23, 12, cedar[5])
    set_px(px, 24, 12, wood[1])
    # Longitudinal split wood grain streaks on Log B row 12
    set_px(px, 10, 12, cedar[6])
    set_px(px, 11, 12, cedar[6])
    set_px(px, 17, 12, cedar[5])
    set_px(px, 18, 12, cedar[5])

    set_px(px, 2, 13, wood[0])
    set_px(px, 3, 13, cedar[5])
    set_px(px, 4, 13, cedar[3])
    set_px(px, 5, 13, cedar[2])
    hline(px, 6, 12, 13, cream[5])
    hline(px, 13, 18, 13, cream[4])
    hline(px, 19, 22, 13, cedar[6])
    set_px(px, 23, 13, cedar[4])
    set_px(px, 24, 13, wood[1])
    set_px(px, 8, 13, cedar[5])
    set_px(px, 9, 13, cedar[5])
    set_px(px, 14, 13, cedar[5])

    # Curved white birch bark underside of split Log B (visible on left half x=2..14)
    set_px(px, 2, 14, wood[0])
    set_px(px, 3, 14, cedar[3])
    set_px(px, 4, 14, white[2])
    hline(px, 5, 9, 14, white[4])
    hline(px, 10, 14, 14, white[3])
    set_px(px, 7, 14, wood[2])
    set_px(px, 12, 14, white[0])

    # Overhanging left bottom outline of Log B
    set_px(px, 3, 15, wood[0])
    set_px(px, 4, 15, wood[0])
    hline(px, 5, 9, 15, wood[1])

    # Log C: Front-right split birch log (x=10..29, y=12..16), poking 2px out right scooped side
    hline(px, 15, 28, 12, wood[1])
    hline(px, 10, 14, 13, wood[1])

    hline(px, 15, 20, 13, white[6])
    hline(px, 21, 25, 13, white[5])
    set_px(px, 26, 13, cedar[3])
    set_px(px, 27, 13, cedar[5])
    set_px(px, 28, 13, cedar[4])
    set_px(px, 29, 13, wood[0])
    set_px(px, 18, 13, wood[2])
    set_px(px, 19, 13, wood[2])

    set_px(px, 9, 14, wood[1])
    hline(px, 10, 15, 14, white[5])
    hline(px, 16, 21, 14, white[4])
    hline(px, 22, 25, 14, white[3])
    set_px(px, 26, 14, cedar[2])
    set_px(px, 27, 14, cedar[4])
    set_px(px, 28, 14, cedar[3])
    set_px(px, 29, 14, wood[0])
    set_px(px, 13, 14, white[0])
    set_px(px, 23, 14, wood[2])

    set_px(px, 9, 15, wood[1])
    hline(px, 10, 16, 15, cedar[5])
    hline(px, 17, 22, 15, cedar[4])
    hline(px, 23, 25, 15, white[2])
    set_px(px, 26, 15, cedar[2])
    set_px(px, 27, 15, cedar[3])
    set_px(px, 28, 15, cedar[2])
    set_px(px, 29, 15, wood[0])

    # Overhanging right bottom outline of Log C
    set_px(px, 27, 16, wood[0])
    set_px(px, 28, 16, wood[0])

    # 4. Front face & scooped side gussets of the stiff red felt carrier bag (y=15..23, x=4..27)

    # Left side gusset (x=4..6, y=15..22)
    vline(px, 4, 15, 22, red[0])
    set_px(px, 5, 15, aka[6])
    vline(px, 5, 16, 18, red[4])
    vline(px, 5, 19, 22, red[3])
    set_px(px, 6, 15, red[4])
    set_px(px, 6, 16, aka[6])
    vline(px, 6, 17, 22, red[2])

    # Right side gusset (x=25..27, y=16..22)
    set_px(px, 25, 16, red[3])
    vline(px, 25, 17, 22, red[1])
    set_px(px, 26, 16, red[2])
    vline(px, 26, 17, 22, maple[1])
    vline(px, 27, 17, 22, maple[0])

    # Front top cut-felt rim curving slightly under log weight (x=7..24, y=16..17)
    hline(px, 7, 9, 15, red[1])
    hline(px, 7, 9, 16, aka[6])
    hline(px, 10, 21, 16, maple[1])
    hline(px, 22, 24, 15, maple[1])
    hline(px, 22, 24, 16, red[3])

    hline(px, 10, 16, 17, aka[6])
    hline(px, 17, 21, 17, red[4])

    # Left front panel (x=7..10, y=17..22)
    rect(px, 7, 17, 9, 20, red[3])
    set_px(px, 7, 17, red[4])
    set_px(px, 8, 18, maple[4])
    set_px(px, 7, 19, maple[4])
    set_px(px, 9, 20, maple[4])
    hline(px, 7, 9, 21, maple[3])
    hline(px, 7, 9, 22, red[2])
    vline(px, 10, 18, 22, red[2])

    # Center front panel between handle straps (x=13..18, y=18..22)
    vline(px, 13, 18, 22, red[1])
    hline(px, 14, 17, 18, red[3])
    set_px(px, 15, 18, maple[4])
    hline(px, 14, 17, 19, maple[4])
    set_px(px, 16, 19, red[3])
    hline(px, 14, 17, 20, maple[3])
    hline(px, 14, 17, 21, red[2])
    hline(px, 14, 17, 22, red[1])
    vline(px, 18, 18, 22, red[2])

    # Right front panel (x=21..24, y=17..22)
    vline(px, 21, 18, 22, red[1])
    hline(px, 22, 24, 17, maple[3])
    hline(px, 22, 24, 18, maple[3])
    set_px(px, 23, 18, red[2])
    hline(px, 22, 24, 19, red[2])
    hline(px, 22, 24, 20, red[2])
    set_px(px, 24, 20, maple[2])
    hline(px, 22, 24, 21, red[1])
    hline(px, 22, 24, 22, maple[2])

    # Vertical sewn handle strap bands on front face (x=11..12 and x=19..20, y=18..22)
    vline(px, 11, 18, 20, red[4])
    vline(px, 11, 21, 22, red[3])
    vline(px, 12, 18, 21, red[3])
    set_px(px, 12, 22, red[2])

    vline(px, 19, 18, 20, red[3])
    vline(px, 19, 21, 22, maple[3])
    vline(px, 20, 18, 21, red[2])
    set_px(px, 20, 22, red[1])

    # Bag bottom base outline & strap bend crease (y=23)
    hline(px, 5, 10, 23, red[0])
    set_px(px, 11, 23, red[2])
    set_px(px, 12, 23, red[1])
    hline(px, 13, 18, 23, maple[0])
    set_px(px, 19, 23, red[1])
    set_px(px, 20, 23, maple[2])
    hline(px, 21, 26, 23, maple[0])

    # 5. Soft opaque ground contact shadow under bag + Front loop handle lying flat forward (y=24..30)
    set_px(px, 28, 22, pavement[0])
    set_px(px, 27, 23, asphalt[0])
    set_px(px, 28, 23, pavement[0])

    set_px(px, 5, 24, pavement[0])
    hline(px, 6, 9, 24, asphalt[0])
    set_px(px, 10, 24, red[0])
    set_px(px, 11, 24, red[4])
    set_px(px, 12, 24, red[3])
    hline(px, 13, 18, 24, asphalt[0])
    set_px(px, 19, 24, red[3])
    set_px(px, 20, 24, red[2])
    set_px(px, 21, 24, red[0])
    hline(px, 22, 26, 24, asphalt[0])
    set_px(px, 27, 24, pavement[0])

    # Hollow flat loop arms on ground (y=25..26, x=14..17 left transparent)
    for y in (25, 26):
        set_px(px, 10, y, red[0])
        set_px(px, 11, y, red[4])
        set_px(px, 12, y, red[3])
        set_px(px, 13, y, red[0])
        # x=14..17 stays transparent (0,0,0,0) inside the flat front loop hole
        set_px(px, 18, y, red[0])
        set_px(px, 19, y, red[3])
        set_px(px, 20, y, red[2])
        set_px(px, 21, y, red[0])
        set_px(px, 22, y, pavement[0])

    # Inner outline of front loop arch (y=27)
    set_px(px, 10, 27, red[0])
    set_px(px, 11, 27, red[4])
    set_px(px, 12, 27, red[3])
    hline(px, 13, 18, 27, red[0])
    set_px(px, 19, 27, red[3])
    set_px(px, 20, 27, red[2])
    set_px(px, 21, 27, red[0])
    set_px(px, 22, 27, pavement[0])

    # Flat front loop cross-strap (y=28)
    set_px(px, 11, 28, red[0])
    hline(px, 12, 15, 28, red[4])
    hline(px, 16, 17, 28, red[3])
    hline(px, 18, 19, 28, maple[3])
    set_px(px, 20, 28, red[0])
    set_px(px, 21, 28, pavement[0])

    # Outer bottom outline of flat front loop handle (y=29) & contact shadow (y=30)
    hline(px, 12, 15, 29, red[0])
    hline(px, 16, 19, 29, maple[0])
    set_px(px, 20, 29, pavement[0])

    set_px(px, 12, 30, pavement[0])
    hline(px, 13, 19, 30, asphalt[0])
    set_px(px, 20, 30, pavement[0])

    return img


def validate_sprite(img, expected_size=(32, 32)):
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
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_felt_log_carrier()
    validate_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-winter-felt-log-carrier.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()