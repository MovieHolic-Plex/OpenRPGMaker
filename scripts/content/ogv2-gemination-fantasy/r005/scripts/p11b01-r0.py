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


ALLOWED_RGABS = set()
RAMP = {}
for r_name, hex_list in PALETTE.items():
    RAMP[r_name] = [hex_to_rgba(h) for h in hex_list]
    for h in hex_list:
        ALLOWED_RGABS.add(hex_to_rgba(h)[:3])


def render_grid(grid, tokens):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        assert len(row) == w, f"Row {y} width {len(row)} != {w}"
        for x, ch in enumerate(row):
            if ch == ".":
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = tokens[ch]
    return img


def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGABS:
                raise ValueError(
                    f"{name}: Invalid RGB {(r,g,b)} (#{r:02x}{g:02x}{b:02x}) at ({x},{y})"
                )


def make_highchair():
    tokens = {
        "S": RAMP["ink"][0],
        "s": RAMP["ink"][1],
        "0": RAMP["floorwood"][0],
        "1": RAMP["floorwood"][1],
        "2": RAMP["floorwood"][2],
        "3": RAMP["floorwood"][3],
        "4": RAMP["floorwood"][4],
        "5": RAMP["floorwood"][5],
        "d": RAMP["wood"][1],
        "e": RAMP["wood"][2],
    }
    # 16x32 strict 3/4 top-down highchair:
    # Scalloped backrest (y=1..7), broad feeding tray top plane (4 rows: y=8..11) + front lip (y=12),
    # visible seat top plane below tray (4 rows: y=14..17) + seat front apron (y=18),
    # 4 splayed legs pushing outward toward bottom with low footboard at y=25..26.
    grid = [
        "................",  # 0
        "....00.00.00....",  # 1: scalloped crest top outline
        "...0550550550...",  # 2: 3 honey-oak scallops
        "...0443443440...",  # 3: scallop upper face
        "...0320320330...",  # 4: backrest spindles / carved panel
        "...0321321320...",  # 5: backrest lower spindles
        "...0433333320...",  # 6: backrest bottom rail
        "..002111111100..",  # 7: side armrests framing back
        ".05555555555550.",  # 8: broad feeding tray TOP surface row 1 (raised rear lip)
        ".05444444444430.",  # 9: feeding tray TOP surface row 2 (recessed well)
        ".05443344444330.",  # 10: feeding tray TOP surface row 3 (wood grain)
        ".05555555555440.",  # 11: feeding tray TOP surface row 4 (front raised rim)
        ".02222222222110.",  # 12: feeding tray FRONT face thickness
        "..000010000000..",  # 13: under-tray shadow & central safety strap post
        "...0444444440...",  # 14: seat TOP surface row 1 (clearly visible below tray)
        "..054444444430..",  # 15: seat TOP surface row 2
        "..054433344330..",  # 16: seat TOP surface row 3
        "..055544444430..",  # 17: seat TOP surface row 4 (front bevel of seat)
        "..022222222110..",  # 18: seat front apron (front vertical face)
        "..041000000310..",  # 19: upper legs emerging under seat corners
        "..0410e00d0310..",  # 20: front legs (cols 2-5, 10-13) + dark rear legs inside (cols 6, 9)
        ".0410.e00d.0310.",  # 21: legs splay outward by 1px
        ".04100e21d00310.",  # 22: side & rear structural stretchers joining legs
        ".0410.e00d.0310.",  # 23: splayed front legs + inner rear legs
        ".0410.e00d.0310.",  # 24: rear legs reach floor level
        "0435555555554310",  # 25: low footboard TOP plane joining splayed front legs
        "0412222222221310",  # 26: low footboard FRONT face + outer splayed legs (cols 0-3, 12-15)
        "0410.SS..SS.0310",  # 27: lower front legs + rear leg contact shadows
        "0410........0310",  # 28: lower front legs continuing forward
        "0210........0210",  # 29: front leg feet tips
        "sSSs........sSSs",  # 30: front feet contact shadow
        "................",  # 31
    ]
    return render_grid(grid, tokens)


def make_hand_truck():
    tokens = {
        "S": RAMP["ink"][0],
        "s": RAMP["ink"][1],
        "0": RAMP["floorwood"][0],
        "1": RAMP["floorwood"][1],
        "2": RAMP["floorwood"][2],
        "3": RAMP["floorwood"][3],
        "4": RAMP["floorwood"][4],
        "5": RAMP["floorwood"][5],
        "i": RAMP["steel"][0],
        "j": RAMP["steel"][1],
        "k": RAMP["steel"][2],
        "l": RAMP["steel"][3],
        "m": RAMP["steel"][4],
        "n": RAMP["steel"][5],
        "o": RAMP["steel"][6],
        "t": RAMP["asphalt"][0],
        "u": RAMP["asphalt"][1],
        "v": RAMP["asphalt"][2],
        "w": RAMP["asphalt"][3],
    }
    # 16x32 strict 3/4 top-down oak sack truck / hand truck:
    # Twin handles rising behind at top (y=1..5), oak side rails with bowed iron barrel braces (y=6..17),
    # TWO large unmistakable round/elliptical solid dark wheels on outer sides (y=16..24, cols 0..3 and 12..15)
    # with steel hubcaps, and a broad flat iron loading toe plate jutting forward on the ground (y=23..29)
    # with 5 rows of clearly visible metallic top plane + front thickness lip.
    grid = [
        "................",  # 0
        "..000......000..",  # 1: twin wooden handle grips top outline
        ".05540....05430.",  # 2: curved wooden grip top highlights
        ".04210....03210.",  # 3: grip underside curve
        "..0420....0310..",  # 4: handle necks curving down into side rails
        "..0420i..i0310..",  # 5: iron handle socket ferrules
        "..042imnnmi310..",  # 6: upper bowed barrel brace (top edge highlight)
        "..0421ikkji310..",  # 7: upper bowed brace front face & shadow
        "..0420....0310..",  # 8: open gap between oak rails (not ladder rungs, wide air + curved metal straps)
        "..042imnnmi310..",  # 9: middle bowed barrel brace (curved forward)
        "..0421ikkji310..",  # 10: middle bowed brace front shadow
        "..0420.ii.0310..",  # 11: central vertical spine strap starting
        "..0420immi0310..",  # 12: central spine strap on oak frame
        "..042imnnmi310..",  # 13: lower bowed barrel brace
        "..0421ikkji310..",  # 14: lower bowed brace shadow
        ".t0420immi0310t.",  # 15: top edge of wheel guards / tyres peeking out
        "twv020immi030vwt",  # 16: TWO WHEELS upper tyre highlight (cols 0-2 & 13-15)
        "twut00immi00tuwt",  # 17: wheels upper rim flanking the oak side shafts
        "twmot0iiii0tomwt",  # 18: wheels bright steel hubcaps (m,o) inside dark tyre ellipse
        "twkltjlllljtlkwt",  # 19: steel axle rod spanning between the two wheels
        "twut04200310tuwt",  # 20: lower half of tyres + lower oak frame legs
        "tvut04200310tuvt",  # 21: bottom curve of wheel tyres
        ".tt0i420031i0tt.",  # 22: bottom outline of wheels + iron shoe brackets
        ".sSiimmmmmmiisS.",  # 23: wheel ground shadows (sS) + rear hinge of broad iron loading toe
        "..iinoooooonii..",  # 24: IRON LOADING TOE TOP SURFACE row 1 (bright top-left light)
        ".iinoooooooonmi.",  # 25: IRON LOADING TOE TOP SURFACE row 2 (flaring wider forward)
        ".iinommmmmmmnli.",  # 26: IRON LOADING TOE TOP SURFACE row 3 (broad flat plate on floor)
        ".iinmmmmmmmmlki.",  # 27: IRON LOADING TOE TOP SURFACE row 4 (scuffed iron texture)
        ".iinoooooooonmi.",  # 28: IRON LOADING TOE TOP SURFACE row 5 (front bevel highlight)
        ".iijkkkkkkkkjjii",  # 29: IRON LOADING TOE FRONT EDGE (chiseled thick lip resting on floor)
        "..sSSSSSSSSSSs..",  # 30: ground contact shadow beneath toe plate
        "................",  # 31
    ]
    return render_grid(grid, tokens)


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-tavern-highchair": make_highchair(),
        "fa-porter-hand-truck": make_hand_truck(),
    }

    for sp_id, img in sprites.items():
        if img.size != (16, 32):
            raise AssertionError(
                f"{sp_id}: Expected size (16, 32), got {img.size}"
            )
        validate_image(img, sp_id)
        out_path = os.path.join(out_dir, f"{sp_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()