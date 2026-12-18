import os
import pathlib
import sys
from PIL import Image

PALETTE_RAMPS = {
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
for k, v in PALETTE_RAMPS.items():
    RAMP[k] = [hex_to_rgba(c) for c in v]
    for c in RAMP[k]:
        ALLOWED_RGB.add(c[:3])


def render_grid(grid, cmap):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        if len(row) != w:
            raise ValueError(f"Row {y} length {len(row)} != {w}")
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = cmap[ch]
    return img


def verify_sprite(img, name, expected_size):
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
                    f"{name}: color {(r,g,b)} not in palette at ({x},{y})"
                )


def make_oil_jar():
    # 16x32 px: A broad ochre fish-oil jar sits in a straw foot ring with thick loop handles
    # beside its open black mouth and a glossy brown drip down its belly.
    cmap = {
        "y": RAMP["yellow"][0],  # #4a3020 jar outline
        "1": RAMP["yellow"][1],  # #7a5420 jar dark shadow
        "2": RAMP["yellow"][2],  # #aa8024 jar mid
        "3": RAMP["yellow"][3],  # #d4ac38 jar bright ochre
        "4": RAMP["yellow"][4],  # #ecd060 jar highlight
        "5": RAMP["yellow"][5],  # #f8eca0 jar specular
        "k": RAMP["kuro"][0],  # #14121f open black mouth deep
        "K": RAMP["kuro"][1],  # #201e30 mouth inner rim shadow
        "d": RAMP["darkwood"][0],  # #140c14 drip darkest outline/core
        "D": RAMP["darkwood"][2],  # #331e22 drip dark brown
        "b": RAMP["wood"][3],  # #633f2e drip rich brown
        "B": RAMP["wood"][5],  # #9b6f44 drip glossy highlight
        "G": RAMP["cream"][6],  # #faf3dc drip wet specular dot
        "s": RAMP["straw"][0],  # #3c3020 straw outline
        "S": RAMP["straw"][1],  # #5f5230 straw shadow
        "w": RAMP["straw"][2],  # #857644 straw mid
        "W": RAMP["straw"][3],  # #aa9c5c straw light
        "H": RAMP["straw"][4],  # #cabe7c straw bright highlight
        "a": RAMP["asphalt"][0],  # #1c1a2c contact shadow
        "A": RAMP["asphalt"][1],  # #2a2838 soft contact shadow
    }
    grid = [
        "................",  # 0
        "................",  # 1
        ".....yyyyyy.....",  # 2  top rear lip of mouth
        "....y433332y....",  # 3  lip highlight
        "...y4KkkkkK2y...",  # 4  open black mouth upper
        "...y3kkkkkk1y...",  # 5  open black mouth center
        "..yy3Kkkbbd2yy..",  # 6  front lip + oil spilling over
        ".y34y43bBbd2y2y.",  # 7  thick loop handles top + neck
        ".y4yy54bGbd2yy1.",  # 8  loop handles hole + shoulder top
        ".y3y4543db322y1.",  # 9  loop handles mid + upper shoulder
        ".y234543bd3221y.",  # 10 handles join broad shoulder
        ".y344433db3221y.",  # 11 upper belly top plane
        ".y34543bBbd221y.",  # 12 belly + glossy brown drip widening
        ".y34433bGbd321y.",  # 13 belly + drip specular
        ".y34433bBbd221y.",  # 14 mid belly + drip
        ".y343333bd3221y.",  # 15 mid belly + drip narrowing
        ".y233333db3211y.",  # 16 lower belly + drip tail
        ".y233223bB2211y.",  # 17 lower belly + drip droplet bead
        ".y233222dd2211y.",  # 18 drip bottom tip
        "..y2322222211y..",  # 19 belly taper
        "..y2222222111y..",  # 20 lower jar wall
        "..y1222221111y..",  # 21 jar base sitting in ring
        ".sSwy122111ysSs.",  # 22 straw foot ring wrapping sides
        ".sWHwy1111yWwSs.",  # 23 straw ring upper twist
        ".sWwwwyyyywWwSs.",  # 24 straw ring front middle
        ".sSWwWwwWwwSSss.",  # 25 straw ring braided texture
        "..ssSWwWwWSSss..",  # 26 straw ring lower curve
        "..Aassssssssaa..",  # 27 straw base outline + shadow
        "...AaaaaaaaaA...",  # 28 contact shadow
        "................",  # 29
        "................",  # 30
        "................",  # 31
    ]
    return render_grid(grid, cmap)


def make_rope_fender():
    # 16x32 px: A pear-shaped rope fender rests on its broad end with a heavy loop
    # folded over the crown and three raised chevrons of tan braid across its face.
    cmap = {
        "c": RAMP["cedar"][0],  # #3b2634 dark rope outline & deep crease
        "1": RAMP["cedar"][1],  # #5a3b38 rope dark shadow
        "2": RAMP["cedar"][2],  # #7a543e rope mid shadow
        "3": RAMP["cedar"][3],  # #9a7048 rope mid-tone
        "4": RAMP["cedar"][4],  # #b88e5c rope light tan
        "5": RAMP["cedar"][5],  # #d2ac78 rope highlight
        "s": RAMP["straw"][0],  # #3c3020 chevron braid dark edge
        "S": RAMP["straw"][2],  # #857644 chevron braid shadow
        "w": RAMP["straw"][3],  # #aa9c5c chevron tan mid
        "W": RAMP["straw"][4],  # #cabe7c chevron tan bright
        "H": RAMP["straw"][5],  # #e4dca4 chevron tan peak highlight
        "a": RAMP["asphalt"][0],  # #1c1a2c contact shadow
        "A": RAMP["asphalt"][1],  # #2a2838 soft contact shadow
    }
    grid = [
        "................",  # 0
        ".....cccccc.....",  # 1  heavy loop top outline
        "....c554432c....",  # 2  folded loop top strand
        "...c54cc1c32c...",  # 3  loop hole + heavy strand folding over
        "...c54c..c42c...",  # 4  loop opening + folded front bend
        "...c43c..c31c...",  # 5  loop base entering crown
        "....c443322c....",  # 6  collar lashing binding loop
        "...c45443321c...",  # 7  top crown plane (3/4 top-down visible)
        "...c55544332c...",  # 8  crown upper dome highlight
        "..c4554443321c..",  # 9  crown widening into pear body
        "..c443sWWs321c..",  # 10 chevron 1 peak (top raised tan braid)
        "..c43sWHHWs21c..",  # 11 chevron 1 upper arms
        ".c44sWHssHWs21c.",  # 12 chevron 1 mid arms
        ".c4sWS4332SWs1c.",  # 13 chevron 1 outer tips + pear body widening
        ".c43S443222S21c.",  # 14 between chevrons 1 & 2
        ".c433sWWWWs221c.",  # 15 chevron 2 peak
        ".c43sWHssHWs21c.",  # 16 chevron 2 mid arms
        ".c4sWS4332SWs1c.",  # 17 chevron 2 wide arms
        ".c3S3433221S21c.",  # 18 between chevrons 2 & 3 (broad belly)
        ".c433sWWWWs221c.",  # 19 chevron 3 peak
        ".c43sWHssHWs21c.",  # 20 chevron 3 mid arms
        ".c3sWS4322SWs1c.",  # 21 chevron 3 wide arms
        ".c3S2433221S11c.",  # 22 below chevron 3 on broad base
        ".c334332221111c.",  # 23 broad braided bottom end
        "..c2332221111c..",  # 24 bottom curve
        "..cc22211111cc..",  # 25 resting base edge
        "..Aaccccccccaa..",  # 26 bottom outline + shadow
        "...AaaaaaaaaA...",  # 27 contact shadow
        "................",  # 28
        "................",  # 29
        "................",  # 30
        "................",  # 31
    ]
    return render_grid(grid, cmap)


def make_flatfish_skate():
    # 32x16 px: One broad copper-brown flatfish covers a low oval carrying board,
    # with both eyes raised on its upper side and its fan tail projecting past the blue front rim.
    cmap = {
        "b": RAMP["blue"][0],  # #101a40 blue board outline
        "B": RAMP["blue"][1],  # #1c3068 blue board dark front rim face
        "u": RAMP["blue"][2],  # #2c4c90 blue board mid rim
        "U": RAMP["blue"][3],  # #4470b0 blue board upper rim
        "L": RAMP["blue"][4],  # #6c98cc blue board rim highlight
        "c": RAMP["cha"][0],  # #24142a copper-brown fish dark outline
        "1": RAMP["cha"][1],  # #3d1f30 fish deep shadow / gill crease
        "2": RAMP["cha"][2],  # #5a2e33 fish dark copper-brown
        "3": RAMP["cha"][3],  # #77423a fish mid-dark copper
        "4": RAMP["cha"][4],  # #95593f fish main copper-brown
        "5": RAMP["cha"][5],  # #b47a4c fish bright copper highlight
        "6": RAMP["cha"][6],  # #d0a068 fish top wet sheen / fin ray highlight
        "o": RAMP["orange"][3],  # #d07a2c rich copper-orange spot
        "y": RAMP["yellow"][4],  # #ecd060 raised eye ring
        "w": RAMP["cream"][6],  # #faf3dc eye specular highlight
        "a": RAMP["asphalt"][0],  # #1c1a2c contact shadow
        "A": RAMP["asphalt"][1],  # #2a2838 soft contact shadow
    }
    grid = [
        "................................",  # 0
        "........bbbbbbbbbbbbbb..........",  # 1  back edge of oval board + fish fin
        ".....bbLUUccccccccccUULbb.......",  # 2  board top rim + fish dorsal edge
        "...bLUUcc566554444332ccUULb.....",  # 3  fish upper wing with marginal fin rays
        "..bLUc565544o4443o33322ccULb....",  # 4  broad diamond/oval body upper side
        ".bLUc554cywc4444443343221cULb...",  # 5  upper raised eye on dorsal surface
        ".bUc544c55445665544o433223ccUb..",  # 6  broad center ridge of flatfish
        ".bUc54c4cywc565544433322345ccUb.",  # 7  second raised eye on same upper side + tail stock
        ".bBcc4444444544o4433221ccccccccc",  # 8  lower body + tail peduncle reaching right edge
        "..bBUcc44344443333221ccuB464554c",  # 9  pectoral fin + fan tail projecting past blue rim
        "...bBBUccc333322221ccUuBb353443c",  # 10 blue front rim under tail + spread fan tail rays
        "...AabBBUUUccccccccUUbBba242332c",  # 11 thick blue front rim of carrying board + fan tail
        ".....AabBBBBBBBBBBBBbbaa.c31221c",  # 12 lower front edge of blue rim + fan tail lower tip
        ".......AAaaaaaaaaaaaaA....ccccc.",  # 13 contact shadow + fan tail outline
        "...........................Aaa..",  # 14 shadow under projecting tail
        "................................",  # 15
    ]
    return render_grid(grid, cmap)


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-harbor-oil-jar": (make_oil_jar(), (16, 32)),
        "fa-harbor-rope-fender": (make_rope_fender(), (16, 32)),
        "fa-harbor-flatfish-skate": (make_flatfish_skate(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        verify_sprite(img, sprite_id, expected_size)
        img.save(out_dir / f"{sprite_id}.png", "PNG")


if __name__ == "__main__":
    main()