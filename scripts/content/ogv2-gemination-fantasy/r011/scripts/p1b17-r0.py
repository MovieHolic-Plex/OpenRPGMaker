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

VALID_RGBS = set()
for ramp in PALETTE.values():
    for c in ramp:
        VALID_RGBS.add(hex_to_rgba(c)[:3])

def get_color(ramp_name, idx):
    return hex_to_rgba(PALETTE[ramp_name][idx])

def validate_image(img, name):
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Sprite {name} has non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Sprite {name} has invalid RGB {(r, g, b)} at ({x}, {y})")

def draw_fa_fan_aloe():
    # 32x32 map for Kumara plicata (Fan Aloe):
    # Two flat distichous fans of fleshy blue-green blades (teal + midori ramps)
    # with coral tips tracing the upper silhouette (brick / red ramps),
    # growing from a forked corky tan trunk (soil + cedar ramps) with horizontal leaf-scar rings
    # over a soft dark ground contact shadow.
    grid = [
        "................................",
        "......rR....rR.................. ",
        ".....rbcR..rbcRrR...............",
        "....rb54cRrb54cbcrR.............",
        "...rb5543cb544354cRrR....rR.....",
        "..rb45432T44332443cRbc..rbcR....",
        "..r544321T433213321Tb5crb54cR...",
        ".rb433211T332213321Tb44b543cR...",
        ".r5432210T322102211T3434432cRrR.",
        ".T3321100T221102210T2333321Tb5cR",
        "..T21100TT211001100T1223221T443c",
        "...TT00T..T11001100T1222210T332c",
        "...........T1000100T0112110T221T",
        "....rR.....TT000000TT011100T110T",
        "...rbcRrR....sCCdc00T001100T00TT",
        "..rb54cbcR..sCeeEdc0TT000000TT..",
        ".rb543b54cR.sCdDCbs...T00000T...",
        ".r54324432cR.sEdDbs...sCCdc0T...",
        ".T33213321cR.sCdcbs..sCeeEdbs...",
        "..T2102210T...sEdbs..sCdDCbs....",
        "...TT01100T...sCdbs..sEdDcbs....",
        ".....T0000T....sEbs..sCdCbs.....",
        ".....sCCdcT....sCdbs.sEdcbs.....",
        ".....sCeeEds....sEdbs.sCcbs.....",
        "......sCdDCbs...sCdDbsscbs......",
        ".......sEdDCbss..sEdDCbcbs......",
        "........sCdDCcbs.sCdDCcbs.......",
        ".........sEddDCbssEddcbs........",
        "..........ssCddDCEddcbss........",
        ".........kKKsCEdDDdcbssKK.......",
        "........kKKKKsCCCccbsKKKKk......",
        ".........kKKKKKKKKKKKKKKk......."
    ]

    cmap = {
        '.': (0, 0, 0, 0),
        ' ': (0, 0, 0, 0),
        # Fleshy blue-green aloe blades (teal ramp + midori highlight)
        'T': get_color("teal", 0),    # #0c2a34 darkest teal outline
        '0': get_color("teal", 1),    # #144a50 deep shadow / blade base
        '1': get_color("teal", 2),    # #20706c lower mid-tone
        '2': get_color("teal", 3),    # #3c9888 main fleshy blue-green body
        '3': get_color("teal", 4),    # #6cbca0 upper lit blade surface
        '4': get_color("teal", 5),    # #a4dcc0 bright top-left highlight
        '5': get_color("midori", 6),  # #a8c49a powdery glaucous highlight
        # Coral tips tracing upper silhouette (brick / red ramps)
        'R': get_color("brick", 1),   # #4a2236 dark coral-red outline
        'r': get_color("brick", 3),   # #893437 shaded coral margin
        'b': get_color("brick", 5),   # #c47452 warm coral tip
        'c': get_color("brick", 6),   # #dc9c74 bright sunlit coral edge
        # Bare tan corky bark trunk with rings (soil + cedar ramps)
        's': get_color("soil", 0),    # #2a1a24 darkest bark outline
        'b_trunk': get_color("soil", 1),
        'c_trunk': get_color("soil", 2),
        'd': get_color("soil", 3),    # #7e5c44 mid corky tan
        'D': get_color("soil", 4),    # #9c7a5a warm tan bark
        'C': get_color("soil", 5),    # #b89a78 light tan bark
        'E': get_color("cedar", 5),   # #d2ac78 sunlit cork ring highlight
        'e': get_color("cedar", 6),   # #e6c898 bright top-left bark highlight
        # Soft contact shadow (ink / pavement / soil dark shades)
        'K': get_color("soil", 0),    # #2a1a24 inner contact shadow
        'k': get_color("pavement", 0) # #2a2640 outer soft shadow edge
    }

    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    for y, row in enumerate(grid):
        row = row.strip()
        for x in range(32):
            ch = row[x] if x < len(row) else '.'
            if ch in ('.', ' '):
                px[x, y] = (0, 0, 0, 0)
            elif ch == 'b' and y >= 15 and x >= 11:
                # Bark dark shade on trunk
                px[x, y] = get_color("soil", 1)
            elif ch == 'c' and y >= 14 and x >= 11:
                # Bark mid-dark shade on trunk
                px[x, y] = get_color("soil", 2)
            else:
                px[x, y] = cmap[ch]

    # Refine central fan blades and add distinct vertical blade ribs & coral tips on lower-left and upper-right fans
    # Let's add a third back-left fan and fuller blade density so it fills the 32x32 canvas richly
    extra_pixels = [
        # Enhance left lower fan (rows 11-22, cols 1-11) for lush 3/4 top-down volume
        (3, 12, 'r'), (4, 12, 'b'), (5, 12, 'c'), (6, 12, 'R'),
        (2, 13, 'r'), (3, 13, 'b'), (4, 13, '5'), (5, 13, '4'), (6, 13, 'c'), (7, 13, 'R'),
        (7, 14, '5'), (8, 14, '4'), (9, 14, 'c'), (10, 14, 'R'),
        (8, 15, '4'), (9, 15, '3'), (10, 15, '2'), (11, 15, 'T'),
        (8, 16, '3'), (9, 16, '2'), (10, 16, '1'), (11, 16, 'T'),
        (8, 17, '2'), (9, 17, '1'), (10, 17, '0'), (11, 17, 'T'),
        (8, 18, '1'), (9, 18, '0'), (10, 18, 'T'),
        # Fill out upper-right fan (rows 4-15, cols 18-30) so both fans spread wide
        (21, 3, 'r'), (22, 3, 'R'),
        (20, 4, 'r'), (21, 4, 'b'), (22, 4, 'c'), (23, 4, 'R'),
        (19, 5, 'r'), (20, 5, 'b'), (21, 5, '5'), (22, 5, '4'), (23, 5, 'c'), (24, 5, 'R'),
        (26, 6, 'r'), (27, 6, 'R'),
        (25, 7, 'r'), (26, 7, 'b'), (27, 7, 'c'), (28, 7, 'R'),
        (25, 8, 'b'), (26, 8, '5'), (27, 8, '4'), (28, 8, 'c'), (29, 8, 'R'),
        (25, 9, '4'), (26, 9, '4'), (27, 9, '3'), (28, 9, 'b'), (29, 9, '5'), (30, 9, 'c'),
        # Add subtle glaucous striations and blade separations in the fans
        (6, 5, '2'), (9, 5, '2'), (13, 5, '2'),
        (6, 6, '1'), (9, 6, '1'), (13, 6, '1'), (17, 6, '2'),
        (5, 7, '1'), (8, 7, '1'), (12, 7, '1'), (16, 7, '1'), (21, 7, '2'),
        (5, 8, '0'), (8, 8, '0'), (12, 8, '0'), (16, 8, '1'), (20, 8, '2'), (24, 8, '2'),
        (19, 9, '1'), (23, 9, '1'), (27, 10, '1'),
        (19, 10, '0'), (23, 10, '1'), (26, 11, '1'),
        (22, 11, '0'), (25, 12, '0'),
        # Root flare details at the base of the corky trunk
        (11, 28, 's'), (12, 28, 'C'), (13, 28, 'd'), (22, 28, 'c'), (23, 28, 's'),
        (11, 29, 's'), (12, 29, 'd'), (21, 29, 'b_trunk'), (22, 29, 's'),
    ]

    for x, y, code in extra_pixels:
        if code == 'b_trunk':
            px[x, y] = get_color("soil", 1)
        elif code == 'c_trunk':
            px[x, y] = get_color("soil", 2)
        else:
            px[x, y] = cmap[code]

    return img

def main():
    if len(sys.argv) < 2:
        out_dir = "."
    else:
        out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-fan-aloe": draw_fa_fan_aloe()
    }

    for sid, img in sprites.items():
        if img.size != (32, 32):
            raise ValueError(f"Sprite {sid} has wrong size {img.size}")
        validate_image(img, sid)
        img.save(os.path.join(out_dir, f"{sid}.png"), "PNG")

if __name__ == "__main__":
    main()