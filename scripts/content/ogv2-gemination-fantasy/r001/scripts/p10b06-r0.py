import sys
import os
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
VALID_RGBS = {c[:3] for ramp in RAMP.values() for c in ramp}

def draw_post(px, x0):
    st = RAMP["stone"]
    ms = RAMP["moss"]
    pave = RAMP["pavement"]
    ink = RAMP["ink"]

    # Contact shadow under post (y=29..30)
    for x in range(x0, x0 + 12):
        px[x, 29] = pave[0]
    for x in range(x0 + 1, x0 + 11):
        px[x, 30] = ink[0]

    # 1. Post Cap - Wide Overhanging Slab in 3/4 view (y=1..8)
    # y=1: Back edge of top plane
    for x in range(x0 + 1, x0 + 11):
        px[x, 1] = st[0]

    # y=2..5: Visible top plane (4 rows deep, flat bright surface lit from top-left)
    for y in range(2, 6):
        px[x0, y] = st[0]
        px[x0 + 11, y] = st[0]
        for x in range(x0 + 1, x0 + 11):
            if y == 2 and x < x0 + 8:
                px[x, y] = st[6]
            elif x == x0 + 1 and y < 5:
                px[x, y] = st[6]
            elif x >= x0 + 9 or y == 5:
                px[x, y] = st[4]
            else:
                px[x, y] = st[5]

    # Raised weathered finial slab centered on the top plane (y=2..4, x0+3..x0+8)
    for x in range(x0 + 3, x0 + 8):
        px[x, 2] = st[6]
    px[x0 + 8, 2] = st[4]
    for x in range(x0 + 3, x0 + 8):
        px[x, 3] = st[5]
    px[x0 + 8, 3] = st[3]
    for x in range(x0 + 3, x0 + 9):
        px[x, 4] = st[2]

    # y=6: Distinct bright front lip / rim of the cap above the front face
    px[x0, 6] = st[0]
    px[x0 + 1, 6] = st[5]
    for x in range(x0 + 2, x0 + 9):
        px[x, 6] = st[6]
    px[x0 + 9, 6] = st[4]
    px[x0 + 10, 6] = st[3]
    px[x0 + 11, 6] = st[0]

    # y=7: Vertical front face of the overhanging cap
    px[x0, 7] = st[0]
    px[x0 + 1, 7] = st[4]
    for x in range(x0 + 2, x0 + 9):
        px[x, 7] = st[3]
    px[x0 + 9, 7] = st[2]
    px[x0 + 10, 7] = st[1]
    px[x0 + 11, 7] = st[0]

    # y=8: Bottom edge of overhang + recessed bevel narrowing into shaft
    px[x0, 8] = st[0]
    px[x0 + 1, 8] = st[0]
    for x in range(x0 + 2, x0 + 10):
        px[x, 8] = st[1]
    px[x0 + 10, 8] = st[0]
    px[x0 + 11, 8] = st[0]

    # 2. Post Shaft (narrower: x0+1..x0+10, y=9..23)
    for y in range(9, 24):
        px[x0 + 1, y] = st[0]
        px[x0 + 10, y] = st[0]
        for x in range(x0 + 2, x0 + 10):
            if y == 9:
                # Deep shadow immediately under the overhanging cap
                px[x, y] = st[1]
            elif y in (14, 19):
                # Horizontal masonry mortar lines
                px[x, y] = st[1] if x >= x0 + 6 else st[2]
            else:
                if x == x0 + 2:
                    px[x, y] = st[4]
                elif x in (x0 + 3, x0 + 4):
                    px[x, y] = st[3]
                elif x in (x0 + 5, x0 + 6, x0 + 7):
                    px[x, y] = st[2]
                else:
                    px[x, y] = st[1]

    # Vertical mortar joints & gothic carved recess on shaft face
    for y in range(10, 14):
        px[x0 + 6, y] = st[1]
    for y in range(15, 19):
        px[x0 + 4, y] = st[2]
        px[x0 + 5, y] = st[3]
    for y in range(20, 24):
        px[x0 + 7, y] = st[1]

    # Weathering cracks and moss accents on shaft
    px[x0 + 3, 11] = st[4]
    px[x0 + 3, 16] = st[4]
    px[x0 + 8, 22] = ms[1]
    px[x0 + 7, 23] = ms[2]
    px[x0 + 8, 23] = ms[1]

    # 3. Stepped Plinth Base (widens back to x0..x0+11, y=24..28)
    # y=24: Top ledge of plinth protruding around shaft
    px[x0, 24] = st[0]
    px[x0 + 1, 24] = st[5]
    for x in range(x0 + 2, x0 + 9):
        px[x, 24] = st[4]
    px[x0 + 9, 24] = st[3]
    px[x0 + 10, 24] = st[2]
    px[x0 + 11, 24] = st[0]

    # y=25..27: Plinth front face
    for y in range(25, 28):
        px[x0, y] = st[0]
        px[x0 + 11, y] = st[0]
        for x in range(x0 + 1, x0 + 11):
            if x == x0 + 1:
                px[x, y] = st[3]
            elif x < x0 + 6:
                px[x, y] = st[2]
            elif x < x0 + 9:
                px[x, y] = st[1]
            else:
                px[x, y] = st[0] if y == 27 else st[1]

    # Moss patches on plinth base
    px[x0 + 2, 26] = ms[2]
    px[x0 + 3, 27] = ms[1]
    px[x0 + 2, 27] = ms[1]
    px[x0 + 8, 27] = ms[0]
    px[x0 + 9, 27] = ms[0]

    # y=28: Bottom outline of post
    for x in range(x0, x0 + 12):
        px[x, 28] = st[0]


def make_gothic_fence():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    px = img.load()

    st = RAMP["stone"]
    ir = RAMP["steel"]
    ms = RAMP["moss"]
    pave = RAMP["pavement"]
    ink = RAMP["ink"]

    # 1. Contact Shadow along the ground (y=29..30)
    for x in range(12, 36):
        px[x, 29] = pave[0]
        if x % 2 == 0:
            px[x, 30] = ink[0]

    # 2. Low Stone Curb Wall between posts (x=11..36, y=22..28)
    # y=22: Back outline of curb top plane
    for x in range(11, 37):
        px[x, 22] = st[0]

    # y=23..24: Visible 3/4 top plane of stone curb (2 rows deep + front rim at y=25)
    for x in range(11, 37):
        px[x, 23] = st[4] if (x % 7 != 0) else st[3]
        px[x, 24] = st[5] if (x % 7 != 0) else st[3]
    # Moss on curb top plane
    px[13, 23] = ms[2]
    px[14, 23] = ms[3]
    px[33, 23] = ms[2]
    px[34, 24] = ms[1]

    # y=25: Front highlight rim of curb top plane
    for x in range(11, 37):
        px[x, 25] = st[4] if x < 30 else st[3]

    # y=26..27: Front face of stone curb
    for x in range(11, 37):
        px[x, 26] = st[2] if (x % 7 != 0) else st[1]
        px[x, 27] = st[1]
    px[12, 27] = ms[1]
    px[13, 27] = ms[0]
    px[23, 27] = ms[1]
    px[34, 27] = ms[0]
    px[35, 27] = ms[0]

    # y=28: Bottom outline of stone curb
    for x in range(11, 37):
        px[x, 28] = st[0]

    # 3. Horizontal Wrought-Iron Rails (x=11..36) with 3/4 top plane + front face
    # Upper rail (y=9..12):
    # y=9: Back dark outline
    # y=10: Bright top plane
    # y=11: Mid-tone front face (avoids 1px stripe sandwich)
    # y=12: Bottom dark outline
    for x in range(11, 37):
        px[x, 9] = ir[0]
        px[x, 10] = ir[4]
        px[x, 11] = ir[2]
        px[x, 12] = ir[0]

    # Lower rail (y=19..22):
    # y=19: Back dark outline
    # y=20: Bright top plane
    # y=21: Mid-tone front face
    # y=22: Bottom dark outline (merges with back of stone curb)
    for x in range(11, 37):
        px[x, 19] = ir[0]
        px[x, 20] = ir[4]
        px[x, 21] = ir[2]
        px[x, 22] = ir[0]

    # Decorative gothic scrolls/arches between bars under upper rail (y=13..14)
    bar_xs = [14, 19, 24, 29, 34]
    for bx in bar_xs:
        if bx - 2 >= 12:
            px[bx - 2, 13] = ir[1]
        if bx + 2 <= 35:
            px[bx + 2, 13] = ir[0]

    # 4. Left & Right Gothic Stone Posts (x=1..12 and x=35..46)
    draw_post(px, 1)
    draw_post(px, 35)

    # Iron rail mounting brackets anchored into post sides (x=11 and x=36)
    for y in (9, 12, 19, 22):
        px[11, y] = ir[0]
        px[36, y] = ir[0]
    for y in (10, 20):
        px[11, y] = ir[3]
        px[36, y] = ir[2]
    for y in (11, 21):
        px[11, y] = ir[1]
        px[36, y] = ir[1]

    # 5. Vertical Wrought-Iron Spear-Tipped Bars (drawn over rails & curb top)
    for idx, bx in enumerate(bar_xs):
        is_tall = (idx == 2)  # Center bar is a taller main finial spear
        tip_y = 2 if is_tall else 4

        # Spear tip point
        px[bx - 1, tip_y] = ir[0]
        px[bx, tip_y] = ir[5]
        px[bx + 1, tip_y] = ir[0]

        # Upper spear head
        px[bx - 1, tip_y + 1] = ir[0]
        px[bx, tip_y + 1] = ir[6]
        px[bx + 1, tip_y + 1] = ir[2]
        px[bx + 2, tip_y + 1] = ir[0]

        # Wide diamond flare of spear head (fleur-de-lis / gothic Pike)
        px[bx - 2, tip_y + 2] = ir[0]
        px[bx - 1, tip_y + 2] = ir[5]
        px[bx, tip_y + 2] = ir[6]
        px[bx + 1, tip_y + 2] = ir[3]
        px[bx + 2, tip_y + 2] = ir[0]

        # Spear neck
        px[bx - 1, tip_y + 3] = ir[0]
        px[bx, tip_y + 3] = ir[4]
        px[bx + 1, tip_y + 3] = ir[1]
        px[bx + 2, tip_y + 3] = ir[0]

        # Collar below spear
        collar_y = tip_y + 4
        px[bx - 1, collar_y] = ir[0]
        px[bx, collar_y] = ir[5]
        px[bx + 1, collar_y] = ir[2]
        px[bx + 2, collar_y] = ir[0]

        # Vertical bar shaft from collar down into stone curb top plane (y=collar_y+1..23)
        for y in range(collar_y + 1, 24):
            px[bx - 1, y] = ir[0]
            if y in (10, 20):
                # Rivet / collar highlight where bar intersects rail top planes
                px[bx, y] = ir[6]
                px[bx + 1, y] = ir[3]
            elif y in (11, 21):
                px[bx, y] = ir[4]
                px[bx + 1, y] = ir[2]
            else:
                px[bx, y] = ir[4] if y < 16 else ir[3]
                px[bx + 1, y] = ir[1]
            px[bx + 2, y] = ir[0]

        # Bar base socket embedded in stone curb top plane (y=24)
        px[bx - 1, 24] = ir[0]
        px[bx, 24] = ir[2]
        px[bx + 1, 24] = ir[0]

    return img


def verify_sprite(img, sprite_id):
    if img.size != (48, 32):
        raise ValueError(f"{sprite_id}: unexpected size {img.size}, expected (48, 32)")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: invalid RGB {(r, g, b)} at ({x}, {y})")


def main():
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    sprite_id = "fa-gothic-fence"
    img = make_gothic_fence()
    verify_sprite(img, sprite_id)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()