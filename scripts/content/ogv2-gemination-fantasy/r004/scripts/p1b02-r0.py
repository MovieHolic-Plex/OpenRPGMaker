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
for ramp in PALETTE.values():
    for c in ramp:
        rgba = hex_to_rgba(c)
        ALLOWED_RGB.add(rgba[:3])


def get_color(ramp_name, idx):
    return hex_to_rgba(PALETTE[ramp_name][idx])


def make_sprite_from_grid(grid, legend):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = legend[ch]
    return img


def validate_and_save(img, path):
    if img.size != (16, 16):
        raise ValueError(f"Expected 16x16 size, got {img.size}")
    px = img.load()
    for y in range(16):
        for x in range(16):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color {(r, g, b)} at ({x}, {y}) not in locked palette"
                )
    img.save(path, "PNG")


def draw_pirate_dice_cup():
    # 3/4 top-down upright oxblood leather dice cup (maple + brick/cha stitches)
    # 1 bone die nestled inside the dark oval mouth (top plane: rows 1..5)
    # 2 bone dice resting in front against the stitched front leather seam
    legend = {
        "s": get_color("asphalt", 0),  # contact shadow
        "m": get_color("maple", 0),  # oxblood outline / darkest leather
        "1": get_color("maple", 1),  # dark shadow leather / inner wall
        "2": get_color("maple", 2),  # mid-dark oxblood leather
        "3": get_color("maple", 3),  # mid-bright oxblood leather
        "4": get_color("maple", 4),  # top-left highlight oxblood leather
        "5": get_color("maple", 5),  # bright rim spec
        "i": get_color("darkwood", 0),  # deep cup hollow inside mouth
        "t": get_color("straw", 3),  # tan/stitch thread on front seam
        "T": get_color("straw", 4),  # bright stitch highlight
        "c": get_color("cream", 0),  # bone die dark outline & pips
        "d": get_color("cream", 2),  # bone die shaded right/bottom face
        "e": get_color("cream", 4),  # bone die mid front face
        "f": get_color("cream", 5),  # bone die lit face
        "g": get_color("cream", 6),  # bone die bright top plane
    }

    grid = [
        "................",  # 0
        "....mmmmmmm.....",  # 1: top back edge of oval mouth
        "...m443cggcm....",  # 2: top rim + bone die top peeking inside mouth
        "..m51iicf411m...",  # 3: dark oval hollow + inner die front/pip
        "..m4332cc211m...",  # 4: front lip of oval mouth (35% top plane)
        "..m4433t2211m...",  # 5: upper cup body + vertical stitched front seam
        "..m3332T2211m...",  # 6: cup body + bright stitch
        "..m3332t2211m...",  # 7: cup body + stitch
        "..m3332T2ccccm..",  # 8: cup body + stitch + die #2 top outline
        "..m32ccccccggcm.",  # 9: die #1 outline + die #2 bright 3/4 top face
        "..m22cggggccfdcm",  # 10: die #1 3/4 top face (with pip) + die #2 front
        "..mm1cfefdccfdcm",  # 11: cup base + die #1 front face + die #2 front
        "...mscfefdccfdcm",  # 12: contact shadow + die #1 & #2 lower faces
        "....scfeddccccc.",  # 13: die #1 bottom edge + die #2 bottom outline
        ".....ccccccss...",  # 14: die #1 bottom outline + contact shadow
        "......sssss.....",  # 15: soft contact shadow under foreground dice
    ]
    return make_sprite_from_grid(grid, legend)


def draw_pirate_message_bottle():
    # Squat sea-green bottle lying diagonally (tarred cork at upper-left,
    # broad rounded glass belly across center/lower-right in 3/4 top-down view,
    # tightly rolled ivory scroll with red band visible inside the belly).
    legend = {
        "s": get_color("asphalt", 0),  # contact shadow underneath bottle
        "k": get_color("kuro", 0),  # tarred cork outline
        "K": get_color("kuro", 1),  # tarred cork dark tar body
        "C": get_color("wood", 2),  # cork warm undertone
        "H": get_color("kuro", 3),  # tar specular highlight on top plane
        "o": get_color("teal", 0),  # darkest sea-green glass outline
        "1": get_color("teal", 1),  # deep shadow sea-green glass (bottom/right)
        "2": get_color("teal", 2),  # mid-dark sea-green glass
        "3": get_color("teal", 3),  # mid-bright sea-green glass (top plane)
        "4": get_color("teal", 4),  # bright top-left glass shoulder highlight
        "5": get_color("teal", 5),  # crisp specular gloss on top plane of belly
        "p": get_color("cream", 1),  # scroll edge / coil shadow inside glass
        "q": get_color("cream", 3),  # scroll shaded bottom roll
        "r": get_color("cream", 5),  # scroll lit top-left body
        "w": get_color("cream", 6),  # scroll bright highlight
        "x": get_color("red", 2),  # crimson wax/ribbon tie around scroll
    }

    grid = [
        "................",  # 0
        "..kkk...........",  # 1: tarred cork upper-left outline
        ".kHKCk..........",  # 2: tarred cork 3/4 top plane & tar sheen
        ".kKCKoo.........",  # 3: cork base fitting into bottle lip
        "..ko433oo.......",  # 4: bottle neck top plane & lip collar
        "...o34333oooo...",  # 5: neck transition to squat broad shoulder
        "....o35544332oo.",  # 6: broad top-left glass plane with bright specular gloss
        "....o345wrr3321o",  # 7: upper belly + top of rolled ivory scroll
        "....o33wrxrp321o",  # 8: center belly + scroll with red ribbon tie
        "....o23prxqq221o",  # 9: scroll lower edge + sea-green glass belly
        "....o223pq2211o",  # 10: lower glass front face showing thickness/depth
        ".....o122222111o",  # 11: shaded lower front wall of squat bottle
        ".....so1122111o.",  # 12: dark sea-green base wall + shadow
        "......soo1111oo.",  # 13: bottom outline + contact shadow
        "........sooooos.",  # 14: bottom right base outline + contact shadow
        ".........sssss..",  # 15: contact shadow under bottle belly
    ]
    # Ensure every row is strictly 16 characters wide
    grid[10] = "....o223pqq2211o"
    return make_sprite_from_grid(grid, legend)


def main():
    if len(sys.argv) < 2:
        out_dir = "."
    else:
        out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-pirate-dice-cup": draw_pirate_dice_cup(),
        "fa-pirate-message-bottle": draw_pirate_message_bottle(),
    }

    for sprite_id, img in sprites.items():
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        validate_and_save(img, out_path)


if __name__ == "__main__":
    main()