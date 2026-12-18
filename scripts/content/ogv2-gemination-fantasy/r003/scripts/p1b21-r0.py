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
    "green": [
        "#0e2a2c",
        "#164838",
        "#247048",
        "#3c9858",
        "#68bc74",
        "#a0dca0",
    ],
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
for name, hexes in PALETTE.items():
    RAMP[name] = [hex_to_rgba(h) for h in hexes]
    for c in RAMP[name]:
        ALLOWED_RGB.add(c[:3])


def render_grid(grid, cmap):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = cmap[ch]
    return img


def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: invalid RGB {(r,g,b)} at ({x},{y})"
                )


def make_diving_helmet():
    # 16x16 beaten copper diving helmet: curved air fitting on crown,
    # round green front viewport with brass bezel, flared brass collar.
    # 3/4 top-down view: crown & upper dome visible on rows 0..5,
    # front viewport on rows 5..11, flared brass collar on rows 11..14, contact shadow row 15.
    cmap = {
        # Copper dome (orange ramp + verdigris touch)
        "c": RAMP["orange"][0],  # #4a2028 copper outline
        "C": RAMP["orange"][1],  # #783420 copper deep shadow
        "o": RAMP["orange"][2],  # #a85420 copper mid-dark
        "O": RAMP["orange"][3],  # #d07a2c copper mid-light
        "p": RAMP["orange"][4],  # #e8a448 copper highlight
        "P": RAMP["orange"][5],  # #f6cc7c copper specular
        "v": RAMP["midori"][4],  # #588868 verdigris patina nick
        # Brass fitting, bezel, collar (yellow ramp)
        "b": RAMP["yellow"][0],  # #4a3020 brass outline
        "B": RAMP["yellow"][1],  # #7a5420 brass dark
        "y": RAMP["yellow"][2],  # #aa8024 brass mid
        "Y": RAMP["yellow"][3],  # #d4ac38 brass light
        "l": RAMP["yellow"][4],  # #ecd060 brass highlight
        "L": RAMP["yellow"][5],  # #f8eca0 brass specular
        # Green viewport (green ramp)
        "g": RAMP["green"][0],  # #0e2a2c glass outline / interior rim
        "G": RAMP["green"][1],  # #164838 deep green glass
        "m": RAMP["green"][2],  # #247048 mid green glass
        "M": RAMP["green"][3],  # #3c9858 bright green glass
        "h": RAMP["green"][4],  # #68bc74 glass gleam
        "H": RAMP["green"][5],  # #a0dca0 glass specular dot
        # Soft contact shadow (asphalt dark)
        "s": RAMP["asphalt"][0],  # #1c1a2c
        "S": RAMP["asphalt"][1],  # #2a2838
    }

    grid = [
        "......bbbb......",  # 0: curved air fitting top outline
        ".....bLYYybbb...",  # 1: fitting top & right-curving pipe elbow
        "....cccccbbYBb..",  # 2: copper crown top outline + curved air pipe
        "...cPOOOOccbBb..",  # 3: top plane of copper crown (top-left lit) + pipe nozzle
        "..cPPOOOOovoc...",  # 4: upper 3/4 dome plane with specular & patina nick
        "..cOpObbbbOoc...",  # 5: dome meets top of round brass viewport bezel
        ".cOOobYllYboCc..",  # 6: upper brass bezel & side copper cheek walls
        ".bYobYGhmMGboBb.",  # 7: side nuts + green viewport upper glass with highlight
        ".bBobhHMMmmgbBb.",  # 8: round green viewport center (specular top-left)
        ".cCobGmmmmGboCc.",  # 9: round green viewport lower half with lattice shade
        "..cCpbYyyBboCc..",  # 10: lower brass bezel + beaten copper neck
        "..bBccbbbbccBb..",  # 11: neck ring / upper collar transition
        ".bYlYbbbbbbBYyb.",  # 12: flared brass breastplate collar top plane
        "bYLPllYYYYYYyBBb",  # 13: wide flared brass collar with bolts (L, Y, B)
        "sbBByLyYYyByBBbs",  # 14: collar front edge rim + bolts + outer shadow
        ".ssbbbbbbbbbbss.",  # 15: bottom brass outline + contact shadow
    ]
    return render_grid(grid, cmap)


def make_sailcloth_bundle():
    # 32x16 folded ochre sail forming a low wedge (taller on left, tapering down to right),
    # top plane clearly visible (~40% height), one brass eyelet exposed on top-left corner,
    # thick cream hems stacked across the front face, plus a dark rope tie cinching the middle.
    cmap = {
        # Ochre sailcloth (yellow + straw ramps for rich ochre folds)
        "o": RAMP["yellow"][0],  # #4a3020 ochre outline & deep crease
        "O": RAMP["yellow"][1],  # #7a5420 ochre dark fold shadow
        "a": RAMP["yellow"][2],  # #aa8024 ochre mid-tone canvas
        "A": RAMP["yellow"][3],  # #d4ac38 ochre lit top plane
        "e": RAMP["yellow"][4],  # #ecd060 ochre bright highlight ridge
        "E": RAMP["yellow"][5],  # #f8eca0 brass eyelet bright specular
        "w": RAMP["straw"][2],   # #857644 weathered ochre canvas texture
        "W": RAMP["straw"][3],   # #aa9c5c warm ochre-straw top weave
        # Thick cream hems stacked across front (cream ramp)
        "k": RAMP["cream"][0],   # #5e4f5c cream hem outline / deep seam
        "K": RAMP["cream"][1],   # #857466 cream hem underside shadow
        "m": RAMP["cream"][2],   # #ab9a78 cream hem mid-dark
        "M": RAMP["cream"][3],   # #cdbd92 cream hem mid
        "c": RAMP["cream"][4],   # #e4d6a8 cream hem lit face
        "C": RAMP["cream"][5],   # #f2e8c4 cream hem bright highlight
        "F": RAMP["cream"][6],   # #faf3dc cream hem peak highlight
        # Rope lashing & eyelet hole interior (wood / asphalt)
        "r": RAMP["wood"][0],    # #1e1420 rope outline & eyelet hole center
        "R": RAMP["wood"][2],    # #4a2e2c rope dark twist
        "t": RAMP["wood"][4],    # #7e5536 rope mid
        "T": RAMP["wood"][5],    # #9b6f44 rope highlight
        # Contact shadow
        "s": RAMP["asphalt"][0], # #1c1a2c contact shadow dark
        "S": RAMP["asphalt"][1], # #2a2838 contact shadow edge
    }

    grid = [
        "................................",  # 0: top margin
        "....oooooooooo..................",  # 1: high left crown of wedge outline
        "..ooeeAAAAAaaaoooooooo..........",  # 2: top-left ridge + slope stepping right
        ".oAeEEeaAAAAWAAArTtooooooo......",  # 3: brass eyelet rim top + ochre top plane + rope wrap
        ".oAeEreaAAAWAAaArTtaAAAaaaoooo..",  # 4: eyelet center hole 'r' surrounded by brass 'E/e/A'
        ".oAaeAaaAAaaooooRTtoAAAaWAAaaao.",  # 5: eyelet bottom rim + diagonal fold crease across top plane
        ".oAAaaaaaoooAAAAtrToaaAAAaaAAao.",  # 6: lower portion of top plane tapering toward right
        ".okkkkkkkAaaAAaaRrRaaaooookkkko.",  # 7: top cream hem edge starts on left & right of front face
        ".kFCCCCCmkkkkkkkrRrkkkkkkmCCCMk.",  # 8: 1st thick cream hem across front face, cinched by rope
        ".kKmmmmKooooooooRrRoooooKmMMmmk.",  # 9: deep fold shadow under 1st hem + ochre tuck
        ".okkkkkkFCCCCCCmrTtmCCCCmkkkkko.",  # 10: 2nd stacked thick cream hem across front face
        ".kFCCCCCmmmmmmKmRrRmKmmmmCCCCMk.",  # 11: 2nd cream hem body & seam shadow
        ".kKmmmmKkkkkkkkkRrRkkkkkKmmmmKk.",  # 12: crease between 2nd and 3rd stacked cream hems
        ".kFCCCCCFCCCCCCmrRrmCCCCCCCCCmk.",  # 13: 3rd thick cream hem stacked along bottom front
        ".skKKKKKKmmmmmmKrrRKmmmmmmKKKks.",  # 14: shaded lower edge of bottom hem + contact shadow corners
        "..sssssskkkkkkkkrrrkkkkkkkssss..",  # 15: bottom outline + soft contact shadow
    ]
    return render_grid(grid, cmap)


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-diving-helmet": (make_diving_helmet(), (16, 16)),
        "fa-sailcloth-bundle": (make_sailcloth_bundle(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(
                f"{sprite_id}: expected size {expected_size}, got {img.size}"
            )
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()