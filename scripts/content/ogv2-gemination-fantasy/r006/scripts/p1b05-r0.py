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
RAMP = {}
for k, shades in PALETTE.items():
    RAMP[k] = [hex_to_rgba(s) for s in shades]
    for c in RAMP[k]:
        ALLOWED_RGB.add(c[:3])


def render_grid(grid, legend):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        assert len(row) == w, f"Row {y} length {len(row)} != {w}"
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = legend[ch]
    return img


def verify_image(img, name, expected_size):
    if img.size != expected_size:
        raise ValueError(
            f"{name}: size {img.size} != expected {expected_size}"
        )
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: invalid color {(r,g,b)} at ({x},{y})"
                )


def make_black_widow_eggs():
    legend = {
        # Root (darkwood / kuro)
        "r": RAMP["darkwood"][0],
        "R": RAMP["darkwood"][1],
        "w": RAMP["darkwood"][2],
        "W": RAMP["darkwood"][3],
        "l": RAMP["darkwood"][4],
        # Silk egg sac (cream)
        "c": RAMP["cream"][0],
        "C": RAMP["cream"][1],
        "s": RAMP["cream"][2],
        "S": RAMP["cream"][3],
        "i": RAMP["cream"][4],
        "I": RAMP["cream"][5],
        "H": RAMP["cream"][6],
        # Charcoal eggs & cavity (asphalt)
        "a": RAMP["asphalt"][0],
        "A": RAMP["asphalt"][1],
        "e": RAMP["asphalt"][2],
        "E": RAMP["asphalt"][3],
        "g": RAMP["asphalt"][4],
        # Contact shadow (ink / pavement)
        "k": RAMP["ink"][0],
        "p": RAMP["pavement"][0],
    }
    grid = [
        "................",  # 0
        "..rRr......rRr..",  # 1
        ".rWlRr....rRwRr.",  # 2
        ".rWwr.cccc.rWwr.",  # 3
        ".rWr.cCiiCc.rWr.",  # 4
        "..rr.ciCscSc.rr.",  # 5
        "..rR.cIciCsc.r..",  # 6
        "..rWrcSIiSsc.rR.",  # 7
        ".rWlwccSSsccrWr.",  # 8
        ".rWlrcIiiSscWwr.",  # 9
        ".rWrcHIiiSscWwr.",  # 10
        "..rrcHIiiSsccrr.",  # 11
        "..rRcHIIiiSscrR.",  # 12
        ".rWwcHIIiiSscWwr",  # 13
        ".rWlccIIiSsccWwr",  # 14
        "rWlwrcIcaacScwRr",  # 15
        "rWlr.cIaEgEascr.",  # 16
        "rWrcIIcaaeEgaSc.",  # 17
        ".rrcHIcaEgAeasc.",  # 18
        ".rRcHIaEgAegasc.",  # 19
        ".rWrcIaeEaEgAsc.",  # 20
        ".rWlcccaEgAeacc.",  # 21
        ".rWlwrcaaeaascR.",  # 22
        "..rWlrciIccSscWr",  # 23
        "..rWlrcIIiiSscWr",  # 24
        ".rWlwrcIIiSsccWr",  # 25
        ".rWlwrrccsScrwRr",  # 26
        "rWlwrkpccccccwRr",  # 27
        "rWlrkpppppppprRr",  # 28
        "rrrr.kppppppkrrr",  # 29
        "......kkkkkk....",  # 30
        "................",  # 31
    ]
    return render_grid(grid, legend)


def make_wax_effigy():
    legend = {
        # Ocher wax (yellow)
        "y": RAMP["yellow"][0],
        "Y": RAMP["yellow"][1],
        "o": RAMP["yellow"][2],
        "O": RAMP["yellow"][3],
        "w": RAMP["yellow"][4],
        "W": RAMP["yellow"][5],
        # Black pins (kuro)
        "k": RAMP["kuro"][0],
        "K": RAMP["kuro"][1],
        "p": RAMP["kuro"][2],
        "P": RAMP["kuro"][4],
        "h": RAMP["kuro"][6],
        # Contact shadow (ink / pavement)
        "s": RAMP["ink"][0],
        "S": RAMP["pavement"][0],
    }
    grid = [
        "................",  # 0
        ".....yyyyy......",  # 1
        "....yWwwwOy.....",  # 2
        "...yWwwwwOoy....",  # 3
        "...yWwOooooy....",  # 4
        "...yWoYyyYoyyyy.",  # 5
        ".yyyWoOwwOyYoooy",  # 6
        "ykpkyyOwwOoOoooy",  # 7
        "ykPhkyyoooOoooYy",  # 8
        ".ykkpkyyYyYooYkp",  # 9
        ".yWwykpkOoooYkPk",  # 10
        ".yWwOykpkOoYkPky",  # 11
        ".yWwOoykpkYkPky.",  # 12
        "..yWOooykPhPky..",  # 13
        "..yYOooYkPkpky..",  # 14
        "...yyOoYkpkykpky",  # 15
        "...yWwYkPkyOykk.",  # 16
        "...yWwOkkyooOoy.",  # 17
        "..yWwwOoooOoooYy",  # 18
        "..yWwOoooOooooYy",  # 19
        "..yWwOoooOoooYyy",  # 20
        "..yWoOoooOooYyy.",  # 21
        ".yyWoOooOooYYy..",  # 22
        "yWwwOoooOooYyy..",  # 23
        "yWwwwOoooOoYoooy",  # 24
        "yWwOooOooooOwwOy",  # 25
        "yYOoYyyOoooOooYy",  # 26
        "syyyyWWwOoooYYys",  # 27
        "sSSyYOooooYYySSs",  # 28
        ".sSSyyyyyyyySSs.",  # 29
        "..ssssssssssss..",  # 30
        "................",  # 31
    ]
    return render_grid(grid, legend)


def make_mourning_wreath():
    legend = {
        # Black thorns (kuro)
        "k": RAMP["kuro"][0],
        "K": RAMP["kuro"][1],
        "t": RAMP["kuro"][2],
        "T": RAMP["kuro"][3],
        "h": RAMP["kuro"][4],
        # Tripod wood (darkwood)
        "d": RAMP["darkwood"][0],
        "D": RAMP["darkwood"][1],
        "w": RAMP["darkwood"][2],
        "W": RAMP["darkwood"][3],
        "l": RAMP["darkwood"][4],
        # Ivory lilies (cream)
        "c": RAMP["cream"][0],
        "C": RAMP["cream"][1],
        "s": RAMP["cream"][2],
        "S": RAMP["cream"][3],
        "i": RAMP["cream"][4],
        "I": RAMP["cream"][5],
        "H": RAMP["cream"][6],
        # Lily stamen / golden center (yellow)
        "y": RAMP["yellow"][3],
        "Y": RAMP["yellow"][5],
        # Broad forked ribbon (ink + stone/kawara purple-gray)
        "r": RAMP["ink"][0],
        "R": RAMP["ink"][1],
        "m": RAMP["ink"][2],
        "M": RAMP["stone"][1],
        "v": RAMP["stone"][2],
        # Contact shadow
        "z": RAMP["ink"][0],
        "Z": RAMP["pavement"][0],
    }
    grid = [
        "..............cccc..............",  # 0
        ".............cHIiSc.............",  # 1
        "........cccc.cHyyIc.cccc........",  # 2
        ".......cHIiSccIIiSccHIiSc.......",  # 3
        "......cHIIyIccCssCccIyIIHc......",  # 4
        "......cCsSssckkcckkcsSsSCc......",  # 5
        "....k..cccccKThkktTKccccc..k....",  # 6
        "....kK....kKTtKddKTtKk....Kk....",  # 7
        "....kTKkkKThTkKwwKkThtKkkKTk....",  # 8
        "...kKThTThtKkkdWwdKkKthTThTKk...",  # 9
        "..kKThTttTKk..dWwd..kKTttThTKk..",  # 10
        "..kThTtkkKk...dWwd...kKkkttTtk..",  # 11
        ".kKThTk.k.....dWwd.....k.kTtTKk.",  # 12
        ".kThTKk.......dWwd.......kKTtTk.",  # 13
        "kKThTk........dWwd........kTtTKk",  # 14
        "kKThTk........dWwd........kTtTKk",  # 15
        ".kThTKk.......dWwd.......kKTtTk.",  # 16
        ".kKThTkk......dWwd......kkTtTKk.",  # 17
        "..kThTtKkk....dWwd....kkKTtTtk..",  # 18
        "...kKTtTTkkk..dWwd..kkkTTtTKk...",  # 19
        "..krrmmmmmrkkKdWwdKkkrmmmmmrrk..",  # 20
        "...rmMvvvMmrrrdWwdrrrMmMvvMmmr..",  # 21
        "...rMmMvMmmMmvmmmmvmMmmMmMmmr...",  # 22
        "...rrrmmmmMmvvvMMvvvmMmmmmrrr...",  # 23
        "...dWwrMmMmvMmrrrrrmMmmMmrdD....",  # 24
        "..dWlwrmMmMmrddWwd.rmMmMmmrWd...",  # 25
        "..dWwdrMmMmr.dDdwWd.rmMmMmrwWd..",  # 26
        ".dWlwdrMmMmr...dWwd..rmMmMmrwWd.",  # 27
        ".dWwd.rMmrMr...dWwd..rMrmMmrwWd.",  # 28
        "zdddz.rMmr.r..zdddz..r..rMmrzddz",  # 29
        "zzzzz.rrr..zzzzZZZZzzzz..rrrzzzz",  # 30
        "......zzz....zzzzzzzz....zzz....",  # 31
    ]
    return render_grid(grid, legend)


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-black-widow-eggs", (16, 32), make_black_widow_eggs()),
        ("fa-wax-effigy", (16, 32), make_wax_effigy()),
        ("fa-mourning-wreath", (32, 32), make_mourning_wreath()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_image(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
    main()