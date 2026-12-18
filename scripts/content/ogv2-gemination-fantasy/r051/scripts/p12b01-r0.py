import os
import random
import sys
from PIL import Image, ImageDraw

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


ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for ramp in PALETTE.values()
    for c in ramp
}


def render_grid(width, height, grid, legend):
    if len(grid) != height:
        raise ValueError(f"Expected {height} rows, got {len(grid)}")
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for y, row in enumerate(grid):
        if len(row) != width:
            raise ValueError(f"Row {y} expected width {width}, got {len(row)}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in legend:
                raise KeyError(f"Unknown symbol {ch!r} at ({x}, {y})")
            draw.point((x, y), fill=legend[ch])
    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at pixel {idx}")


def draw_red_clay_flake():
    # 16x16 patch of dry cracked red-brown clay earth in 3/4 view:
    # 4 interlocking angular mud-crack polygons separated by dark crack fissures,
    # with the front-right flake curling upward to expose its dark red-clay underside
    # and the recessed soil bed beneath it.
    legend = {
        "O": hex_to_rgba(PALETTE["cha"][0]),   # deepest clay outline & polygon crack line
        "c": hex_to_rgba(PALETTE["cha"][1]),   # secondary crack shadow
        "e": hex_to_rgba(PALETTE["cha"][2]),   # shaded front slab thickness
        "E": hex_to_rgba(PALETTE["aka"][3]),   # lit red-clay slab edge
        "u": hex_to_rgba(PALETTE["aka"][1]),   # deep shaded dark-clay underside
        "U": hex_to_rgba(PALETTE["aka"][2]),   # exposed dark red-clay underside under curl
        "d": hex_to_rgba(PALETTE["cha"][4]),   # recessed dry red-brown clay top
        "m": hex_to_rgba(PALETTE["aka"][4]),   # mid red-brown terracotta clay top
        "M": hex_to_rgba(PALETTE["cha"][5]),   # warm sun-baked earth top
        "l": hex_to_rgba(PALETTE["aka"][5]),   # warm lit terracotta clay
        "L": hex_to_rgba(PALETTE["cha"][6]),   # sun-bleached dry clay rim & curl ridge
        "H": hex_to_rgba(PALETTE["cha"][7]),   # brightest sun-bleached curled corner lip
        "S": hex_to_rgba(PALETTE["soil"][0]),  # deep cast shadow & contact shadow
        "s": hex_to_rgba(PALETTE["soil"][1]),  # exposed soil bed & soft shadow edge
    }
    grid = [
        "......OOOOOOO...",
        ".OOOOOLlMmmmOO..",
        "OLLMmdOlmmdmdO..",
        "OLmmdmOmmddmdO..",
        "OmmdddOdmdddcOO.",
        "OddddmcOOcOOOHO.",
        ".OOOOddOdmmMlHO.",
        "OLlMmOcOmMmlLEO.",
        "OLMmmmOdmMlLEUO.",
        "OMmmmdOmMlLEUuO.",
        "OmmddmOMlLEUuOs.",
        "OdmdddOlLEuOSss.",
        "OEEEeeOeeuOSSSS.",
        ".OOOOOOOOOSSSSs.",
        "..sSSSSSSSs.....",
        "................",
    ]
    return render_grid(16, 16, grid, legend)


def draw_white_poplar_snag():
    # 32x48 stout, short white poplar stump in 3/4 view:
    # broad flat jagged broken wood cross-section (zero upright points or split ears),
    # warm brown heartwood/sapwood rings and fracture shelves, outward/downward curling
    # white bark strips on left, center, and right exposing upper brown wood,
    # small dark diamond poplar knots, rough fissured root buttresses, and contact shadow.
    legend = {
        "S": hex_to_rgba(PALETTE["soil"][0]),   # primary ground contact shadow
        "s": hex_to_rgba(PALETTE["soil"][1]),   # soft outer contact shadow step
        "K": hex_to_rgba(PALETTE["stone"][0]),  # dark bark outline, root cleft & knot core
        "k": hex_to_rgba(PALETTE["stone"][1]),  # dark knot rim & basal bark fissure
        "g": hex_to_rgba(PALETTE["stone"][2]),  # rough basal grey-brown bark
        "0": hex_to_rgba(PALETTE["white"][0]),  # lit-side white-bark outline & deep bark shade
        "1": hex_to_rgba(PALETTE["white"][1]),  # shaded right-side poplar bark
        "2": hex_to_rgba(PALETTE["white"][2]),  # mid-shaded poplar bark & lenticel striation
        "3": hex_to_rgba(PALETTE["white"][3]),  # neutral pale poplar bark
        "4": hex_to_rgba(PALETTE["white"][4]),  # creamy off-white lit bark
        "5": hex_to_rgba(PALETTE["white"][5]),  # bright top-left white poplar bark
        "6": hex_to_rgba(PALETTE["white"][6]),  # purest chalk-white bark highlight
        "W": hex_to_rgba(PALETTE["wood"][0]),   # dark wood outline & under-bark cast shadow
        "w": hex_to_rgba(PALETTE["wood"][1]),   # heartwood pith & fracture crack shadow
        "d": hex_to_rgba(PALETTE["wood"][2]),   # deep shaded brown wood
        "b": hex_to_rgba(PALETTE["wood"][3]),   # shaded warm brown wood & growth ring
        "m": hex_to_rgba(PALETTE["wood"][4]),   # mid warm brown exposed trunk wood
        "c": hex_to_rgba(PALETTE["cedar"][3]),  # warm golden-brown wood & inner bark
        "C": hex_to_rgba(PALETTE["cedar"][4]),  # lit warm brown wood & top rings
        "l": hex_to_rgba(PALETTE["cedar"][5]),  # bright sapwood on broken top table
        "L": hex_to_rgba(PALETTE["cedar"][6]),  # top-left broken wood shelf highlight
    }
    grid = [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        ".........WWWWWWWWWWWWW..........",
        ".......WWLLLLllllCCCcbWW........",
        ".....WWLlCCCcmmmmmbbccmbW.......",
        ".....WLlCCcmmmmbbbmmccclbW......",
        ".....WLlCcmbbbbbbwwwddclbW......",
        ".....WLlCcmbwdwbmLLLllCcbW......",
        ".....WllCCmmbbbbccCCCcmmbW......",
        ".....WClCCCcccwwddmmmmbcmW......",
        "......WClLLLllCCCcLLllcbbW......",
        "......WWCmmbWWCcmmCCmbbddW......",
        "..0000WdcCCccmcCcmmbbbddWW......",
        ".066550WdCCccmmccmmbbdddwWWWW...",
        ".0654cWWdCCccmmmmbbbdddwwCCccK..",
        "K654cmW06CCccmmmbbbbdddwWcmm21K.",
        "K54KWdW065CCccmmmbbbbddWKdbK321K",
        "K43K.WW0654CCcmmmmbbK21K..K321K.",
        "K32K..0665406654KbbK321K...K21K.",
        ".KK...0655405432KK33210kK..K21K.",
        "......065544KKKKk32kKk10K...K1K.",
        "......0655k444333222k110K...KK..",
        "......065kKKk4433322110kK.......",
        ".....0665536444322221100kK......",
        ".....0665544322332221100kK......",
        ".....066555444443322110kkK......",
        ".....0665554443kk322110kkK......",
        ".....066554443kKKk21100kkK......",
        ".....0655kKk4432422110gkkK......",
        ".....05544544332221100gkkK......",
        "....055433444322k2110ggkkKK.....",
        "...055432k54433kK2210ggkk10K....",
        "..054432gK44432gK2110gkK110kK...",
        ".K5432ggKK44322gKK210gkKK10gkK..",
        ".K32ggkKKSK432gkKK10ggkKSK0gkkK.",
        ".KKKKKKSSsK32ggkKK0ggkKSsKKKKKKs",
        "..sSSSSs..KKKKKKKSKKKKSSSSSSSSs.",
        "...........sSSSSSSSSSSSs........",
        "................................",
        "................................",
    ]
    return render_grid(32, 48, grid, legend)


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    random.seed(1337)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wilds-red-clay-flake", (16, 16), draw_red_clay_flake()),
        ("fa-wilds-white-poplar-snag", (32, 48), draw_white_poplar_snag()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()