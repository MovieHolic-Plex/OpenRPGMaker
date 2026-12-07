import sys
import os
from PIL import Image

PALETTE_RAW = {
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

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGBS = {c[:3] for cols in PAL.values() for c in cols}

def render_grid(grid, cmap):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        assert len(row) == w, f"Row {y} width mismatch: {len(row)} != {w}"
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = cmap[ch]
    return img

def validate_image(img, expected_size):
    assert img.size == expected_size, f"Expected size {expected_size}, got {img.size}"
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if a != 255:
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")

def draw_earwig_pot():
    cmap = {
        "O": PAL["orange"][0],
        "o": PAL["orange"][1],
        "p": PAL["orange"][2],
        "P": PAL["orange"][3],
        "q": PAL["orange"][4],
        "Q": PAL["orange"][5],
        "C": PAL["cream"][0],
        "c": PAL["cream"][2],
        "k": PAL["cream"][4],
        "K": PAL["cream"][5],
        "S": PAL["straw"][0],
        "s": PAL["straw"][1],
        "t": PAL["straw"][2],
        "T": PAL["straw"][3],
        "u": PAL["straw"][4],
        "U": PAL["straw"][5],
        "W": PAL["wood"][0],
        "w": PAL["wood"][1],
        "x": PAL["wood"][2],
        "X": PAL["wood"][3],
        "y": PAL["wood"][4],
        "Y": PAL["wood"][5],
        "D": PAL["soil"][0],
        "d": PAL["soil"][1],
        "e": PAL["soil"][2],
    }

    # 16x32 pixel grid: upside-down orange terracotta flowerpot on a short hazel stake,
    # knotted cord through the top drainage hole, pale straw spilling from lower rim.
    grid = [
        "................",  # 0
        "......CCC.......",  # 1: cord loop top
        ".....CkKkc......",  # 2: cord loop sides
        ".....OOcOO......",  # 3: pot base back rim + knot
        "....OqQKcPo.....",  # 4: top plane (3/4 view) + knot in drainage hole
        "...OqQQOCPPo....",  # 5: top plane + dark drainage hole center
        "...OPqqqpPPo....",  # 6: top plane front highlight edge
        "...OooqQPPoo....",  # 7: recessed neck under base lip
        "..OqQPPPPpppo...",  # 8: upper conical body
        "..OqQPPPPpppo...",  # 9: upper-mid body
        "..OqQPPpPppoo...",  # 10: mid body
        ".OqQQPPPpppooo..",  # 11: lower-mid flared body
        ".OqQPPPPpppooo..",  # 12: lower body above collar
        "OOqQQPPPpppoooOO",  # 13: heavy inverted rim collar (top edge)
        "OqQQQPPPPpppoooO",  # 14: heavy inverted rim collar (front face)
        "OooqQPPPPpppoooO",  # 15: rim underside overhang
        ".OSuUTtStTuUsSO.",  # 16: pale straw stuffed and spilling from mouth
        "..SuUTtWWtTuUs..",  # 17: spilling straw flanks + hazel stake top in shadow
        "..STuUsWwxTuTS..",  # 18: straw wisps + stake top
        "...SsuSWYxtsS...",  # 19: hanging straw strands + stake
        "....S.SWYxtS....",  # 20: straw tips + hazel stake with bark texture
        "......SWYxw.....",  # 21: stake + left straw tip
        ".......WYxW.....",  # 22: hazel stake shaft
        ".......WxxW.....",  # 23: hazel stake bark nod/ring
        ".......WYxW.....",  # 24: hazel stake shaft
        ".......WYxW.....",  # 25: hazel stake shaft
        ".......WYxW.....",  # 26: hazel stake shaft
        "......DWYxwD....",  # 27: stake entering soil
        ".....DdWxxwdd...",  # 28: contact shadow + soil mound
        "....DddWWWWddd..",  # 29: contact shadow base
        ".....DddddddD...",  # 30: soft opaque contact shadow
        "................",  # 31
    ]
    img = render_grid(grid, cmap)
    validate_image(img, (16, 32))
    return img

def draw_pear_espalier_fan():
    cmap = {
        "W": PAL["wood"][0],
        "w": PAL["wood"][1],
        "x": PAL["wood"][2],
        "X": PAL["wood"][3],
        "y": PAL["wood"][4],
        "Y": PAL["wood"][5],
        "Z": PAL["wood"][6],
        "D": PAL["darkwood"][0],
        "d": PAL["darkwood"][1],
        "e": PAL["darkwood"][2],
        "E": PAL["darkwood"][3],
        "f": PAL["darkwood"][4],
        "F": PAL["darkwood"][5],
        "G": PAL["foliage"][0],
        "g": PAL["foliage"][1],
        "h": PAL["foliage"][2],
        "H": PAL["foliage"][3],
        "l": PAL["foliage"][4],
        "L": PAL["foliage"][5],
        "M": PAL["foliage"][6],
        "Y0": PAL["yellow"][0],
        "p": PAL["yellow"][1],
        "P": PAL["yellow"][2],
        "q": PAL["yellow"][3],
        "Q": PAL["yellow"][4],
        "R": PAL["yellow"][5],
        "S": PAL["straw"][0],
        "s": PAL["straw"][2],
        "t": PAL["straw"][4],
        "T": PAL["straw"][5],
        "B": PAL["soil"][0],
        "b": PAL["soil"][1],
        "c": PAL["soil"][2],
    }

    # Single-char alias for yellow[0] outline if needed
    cmap["J"] = PAL["yellow"][0]

    # 32x32 pixel grid: 5 short pear branches spreading in a low fan from a single trunk,
    # wooden trellis posts & rails behind, lush 3/4 top canopy with green-gold pears above,
    # and pale raffia ties clearly visible against dark front shoots below.
    grid = [
        "................................",  # 0
        "....WW....................WW....",  # 1: trellis posts top plane (3/4 view)
        "....WYW.....GGGGGGGG.....WYW....",  # 2: posts top + central canopy crown
        "....WwxGGGGGGMMLlLLGGGGGGWwx....",  # 3: lush top plane of foliage canopy
        "...GGGGGMMLlHllQRqlHLlMMGGGGG...",  # 4: top canopy + center top pear highlight
        "..GGMMLlHllLhlQRRQlhLllHlLMMGG..",  # 5: top canopy + bright green-gold pear
        ".GGMLlHllQRqlhlqqPhlQRqlHllLMGG.",  # 6: upper side pears nestled in canopy
        ".GMLHlLhlQRRQlhllhlQRRQlhLlHLMG.",  # 7: plump green-gold pears
        ".GMLhLllhlqqPhlMLlhPqqPhllLhLMG.",  # 8: pear bases + mid-canopy top plane
        "WWyZWWWWhlGGGGhLLhGGGGhlWWWWyZWW",  # 9: upper wooden trellis rail + foliage
        "WwxXxxwGhlQRRQlhhhlQRRQlhGwxXxxW",  # 10: outer green-gold pears + rail shadow
        ".GMLhHGGhlPqqPhGGGhPqqPhGGHhLMG.",  # 11: outer pear bottoms + leaf clusters
        ".GGhHggggGghhhGDeDGhhhGgghggHhGG",  # 12: shaded underside of canopy + center shoot
        "..GGGG..DfeG..GDfDG..GefD..GGGG.",  # 13: 5 fan shoots emerging from canopy
        "....WW..STtS..DSTtS..STtS..WW...",  # 14: pale raffia ties on upper 3 branches
        "....Wxx..tsD..GDtsG..Dst..xxW...",  # 15: raffia knots + dark front shoots
        "....Wwx...Dfe..DfD..efD...xwW...",  # 16: inner branches converging
        "..GGGG.....Dfe.DfD.efD.....GGGG.",  # 17: outer low fan branch leaf tips
        ".GGMLhDfe...DfeDfDefD...efDhLMGG",  # 18: outer low branches spreading wide
        "WWyZWWSTtSWWWDeDfDeDWWWSSTtSWyZWW"[0:32],  # 19 placeholder replaced below
    ]

    grid = [
        "................................",  # 0
        "....WW....................WW....",  # 1: trellis post tops (3/4 top plane)
        "....WYW.....GGGGGGGG.....WYW....",  # 2: post tops + crown of foliage
        "....WwxGGGGGGMMLlLLGGGGGGWwx....",  # 3: sunlit top plane of canopy
        "...GGGGGMMLlHllQRqlHLlMMGGGGG...",  # 4: canopy top + top center pear tip
        "..GGMMLlHllLhlQRRQlhLllHlLMMGG..",  # 5: plump green-gold pear in top crown
        ".GGMLlHllQRqlhlqqPhlQRqlHllLMGG.",  # 6: pair of green-gold pears on left/right
        ".GMLHlLhlQRRQlhllhlQRRQlhLlHLMG.",  # 7: sunlit bellies of upper pears
        ".GMLhLllhlqqPhlMLlhPqqPhllLhLMG.",  # 8: shaded bases of upper pears + leaves
        "WWyZWWWWhlGGGGhLLhGGGGhlWWWWyZWW",  # 9: upper horizontal trellis rail + canopy
        "WwxXxxwGhlQRRQlhhhlQRRQlhGwxXxxW",  # 10: two more green-gold pears flanking center
        ".GMLhHGGhlPqqPhGGGhPqqPhGGHhLMG.",  # 11: lower pear bases + foliage clusters
        ".GGhHggggGghhhGDeDGhhhGgghggHhGG",  # 12: canopy underside shadow + center shoot
        "..GGGG..DfeG..GDfDG..GefD..GGGG.",  # 13: inner & mid dark shoots emerging
        "....WW..STtS..DSTtS..STtS..WW...",  # 14: pale raffia ties against dark shoots
        "....Wxx..tsD..GDtsG..Dst..xxW...",  # 15: raffia tie tails + dark shoots
        "....Wwx...Dfe..DfD..efD...xwW...",  # 16: 3 upper shoots angling toward trunk
        "..GGGG.....Dfe.DfD.efD.....GGGG.",  # 17: outer fan branch foliage clusters
        ".GGMLhDfe...DfeDfDefD...efDhLMGG",  # 18: low outer branches #1 and #5
        "WWyZWWSTtSWWWDeDfDeDWWWWSTtSWyZW",  # 19: lower trellis rail + outer raffia ties
        "WwxXxxWtsDxxwDfeDfefDwxwDstWxXxW",  # 20: lower rail front face + 5 shoots joining
        "....Wwx.Dfe..GDfFfFDG..efD.xwW..",  # 21: low branches sweeping into main crotch
        "....Wwx..Dfe..DffffD..efD..xwW..",  # 22: fan union above single trunk
        "....Wwx...Dfe.DSTtSD.efD...xwW..",  # 23: central raffia binding on main union
        "....Wwx....DfeDDtsDDefD....xwW..",  # 24: lower branch union + raffia tails
        "....Wwx.....DffFffFffD.....xwW..",  # 25: single sturdy pear trunk
        "....Wwx......DffFFffD......xwW..",  # 26: single trunk mid-shaft
        "....Wwx......DffFFffD......xwW..",  # 27: single trunk base
        "...BWwxB.....DffFFffD.....BxwWB.",  # 28: posts & trunk entering soil
        "..BbbWWbB...BDfeEEefDB...BbWWbbB",  # 29: root flare + soil contact shadow
        "...BbbbbB..BbbDDDDDDbbB..BbbbbB.",  # 30: soft opaque contact shadows
        "............BbbbbbbbbB..........",  # 31: central trunk contact shadow base
    ]

    img = render_grid(grid, cmap)
    validate_image(img, (32, 32))
    return img

def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-earwig-pot": (draw_earwig_pot(), (16, 32)),
        "fa-pear-espalier-fan": (draw_pear_espalier_fan(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_image(img, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")

if __name__ == "__main__":
    main()