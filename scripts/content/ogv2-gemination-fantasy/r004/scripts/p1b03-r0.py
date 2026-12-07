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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = set()
for ramp in PALETTE.values():
    for hex_code in ramp:
        rgba = hex_to_rgba(hex_code)
        ALLOWED_RGB.add(rgba[:3])


def render_grid(grid, legend):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        if len(row) != w:
            raise ValueError(f"Row {y} width {len(row)} != {w}")
        for x, ch in enumerate(row):
            if ch == ".":
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = legend[ch]
    return img


def validate_image(img, expected_size):
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def make_fulgurite():
    legend = {
        # Fused tan sand crust (cream ramp)
        "0": hex_to_rgba(PALETTE["cream"][0]),
        "1": hex_to_rgba(PALETTE["cream"][1]),
        "2": hex_to_rgba(PALETTE["cream"][2]),
        "3": hex_to_rgba(PALETTE["cream"][3]),
        "4": hex_to_rgba(PALETTE["cream"][4]),
        "5": hex_to_rgba(PALETTE["cream"][5]),
        "6": hex_to_rgba(PALETTE["cream"][6]),
        # Exposed dark olive glass along split front & tubular mouth (moss ramp)
        "m": hex_to_rgba(PALETTE["moss"][0]),
        "n": hex_to_rgba(PALETTE["moss"][1]),
        "o": hex_to_rgba(PALETTE["moss"][2]),
        "p": hex_to_rgba(PALETTE["moss"][3]),
        "q": hex_to_rgba(PALETTE["moss"][4]),
        "r": hex_to_rgba(PALETTE["moss"][5]),
        # Sand drift & contact shadow (soil / cedar ramps)
        "s": hex_to_rgba(PALETTE["soil"][0]),
        "t": hex_to_rgba(PALETTE["soil"][1]),
        "u": hex_to_rgba(PALETTE["soil"][2]),
        "a": hex_to_rgba(PALETTE["cedar"][0]),
        "b": hex_to_rgba(PALETTE["cedar"][1]),
        "c": hex_to_rgba(PALETTE["cedar"][2]),
        "d": hex_to_rgba(PALETTE["cedar"][3]),
        "e": hex_to_rgba(PALETTE["cedar"][4]),
        "f": hex_to_rgba(PALETTE["cedar"][5]),
    }

    # 16x32 px grid: crooked fork of fused tan sand with broken tubular mouth
    # at top (3/4 top-down view), dark olive glass exposed down the split front,
    # rising from a small desert sand drift with contact shadow.
    grid = [
        "................",  # 0
        ".....00000......",  # 1  Top broken tubular mouth back rim
        "....0565430.....",  # 2  Lit top-left rim edge
        "...054mmn320....",  # 3  Hollow dark olive glass mouth interior
        "...04mnopm20....",  # 4  Deep glassy mouth + specular highlight
        "....034m210000..",  # 5  Front notched lip of mouth + right fork bud
        "....054m3005640.",  # 6  Right branch broken tubular mouth (top plane)
        "...043mn204mn320",  # 7  Right branch glass hole + main stem split
        "..054mnq203nm310",  # 8  Crooked left bend + right fork rim
        "..043mpo21043210",  # 9  Main fork and right fork converging
        ".043mno21043210.",  # 10 Crooked fused sand ridges
        ".043mnq2134210..",  # 11 Y-junction merges; olive glass channel
        "..043mno33210...",  # 12
        "..054mnpo210....",  # 13
        "...043mno210....",  # 14 Crooked knee in stem
        "...054mnp3210...",  # 15
        "..043mnoq3210...",  # 16 Split front face widens, showing dark olive glass
        "..054mnpo210....",  # 17
        "...043mno210....",  # 18
        "...054mnq3210...",  # 19
        "....043mno210...",  # 20
        "...043mnpo210...",  # 21 Fused sand nodules around base
        "..aefe4mno21cb..",  # 22 Top plane of small sand drift
        ".afed43mn21dcba.",  # 23 Fulgurite rooted into drift mound
        "afedc32110dcba..",  # 24 Front face of sand drift + fulgurite root
        "afeddcbbaadcbas.",  # 25 Shaded lower drift + right shadow
        ".abccbbaaabbas..",  # 26
        "..sssttuuttsss..",  # 27 Soft contact shadow under drift
        "....ssssssss....",  # 28
        "................",  # 29
        "................",  # 30
        "................",  # 31
    ]
    return render_grid(grid, legend)


def make_tumbleweed():
    legend = {
        # Straw-colored outer crown & sunlit looping twigs (straw ramp)
        "0": hex_to_rgba(PALETTE["straw"][0]),
        "1": hex_to_rgba(PALETTE["straw"][1]),
        "2": hex_to_rgba(PALETTE["straw"][2]),
        "3": hex_to_rgba(PALETTE["straw"][3]),
        "4": hex_to_rgba(PALETTE["straw"][4]),
        "5": hex_to_rgba(PALETTE["straw"][5]),
        # Darker inner/front branches & shadow tangles (wood ramp)
        "w": hex_to_rgba(PALETTE["wood"][0]),
        "x": hex_to_rgba(PALETTE["wood"][1]),
        "y": hex_to_rgba(PALETTE["wood"][2]),
        "z": hex_to_rgba(PALETTE["wood"][3]),
        "A": hex_to_rgba(PALETTE["wood"][4]),
        # Opaque contact shadow on desert ground (soil ramp)
        "s": hex_to_rgba(PALETTE["soil"][0]),
        "t": hex_to_rgba(PALETTE["soil"][1]),
        "u": hex_to_rgba(PALETTE["soil"][2]),
    }

    # 32x32 px grid: loose ball of straw-colored tumbleweed in 3/4 top-down view.
    # Upper 35-40% shows looping sunlit straw twigs across the crown;
    # lower front face shows darker intersecting branches with broad transparent gaps
    # ('.') revealing the hollow cage-like structure and inner shadow behind it.
    grid = [
        "................................",  # 0
        "..........0000...00000..........",  # 1  Stray looping twigs at top crown
        ".......00045540003443200........",  # 2
        ".....004554321345421003400......",  # 3  Crown top-left bright highlight loops
        "....045421001245310123443200....",  # 4
        "...04531034454321345431012330...",  # 5  Interlocking top crown loops
        "..0453104542101245421012344320..",  # 6
        "..0541035310wxy1353102344210320.",  # 7  Small crown openings over dark core
        ".0453035410w..xy0453101234310320",  # 8
        ".054104420wx...yx045421013431030",  # 9  Broad looping straw ribs across crown
        "0453035310x.....yx03543200243020",  # 10
        "05420442103443210yx0245431033120",  # 11 Front rim of top crown loop
        "043103310245543210yx013442102210",  # 12 Transition from sunlit crown to front
        "032101234432101233210wxy23201210",  # 13
        "04321001210wx..xy123210wx1210210",  # 14 Front face: dark branches + broad gaps
        ".03432100wxyz...zyx012210wx1010.",  # 15
        ".02343210xyzA..w..zyx01210w1110.",  # 16 Broad transparent hollow gaps at front
        ".0123210wyzA..wx...zyxw0110w10..",  # 17
        "..01210wyzA..wxy....zyxw010wx0..",  # 18 Crisscrossing dark wood branches
        "..02210xzA..wxyzA..w.zyxw10wx0..",  # 19
        "..01210xz..wxyzA..wx..zyxw0wx0..",  # 20
        "...0110xyzwxyzA..wxy...zyxwwx0..",  # 21
        "...01210wxyzzA..wxyz..w.zyxwx0..",  # 22 Lower looping dark branches
        "....012210wxyz.wxyz..wx.zyxwx0..",  # 23
        "....0w12210wxyzwxy..wxyzyxwx0...",  # 24
        ".....0wx1210wxyzxyzwxyzyxwx0....",  # 25 Bottom tangle converging at base
        "......0wxx110wxyzyxxyzyxwx0s....",  # 26
        ".....ss0wwxx00wwxyyxyxxww0sss...",  # 27 Base resting on soft contact shadow
        "....ssssss00wwwwwwwwwww00sssss..",  # 28
        ".....ssssssssstttttttssssssss...",  # 29 Opaque contact shadow
        "........ssssssssssssssssss......",  # 30
        "................................",  # 31
    ]
    return render_grid(grid, legend)


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-desert-fulgurite": (make_fulgurite(), (16, 32)),
        "fa-desert-tumbleweed": (make_tumbleweed(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        validate_image(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
    main()