import sys
import os
from pathlib import Path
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
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

VALID_RGBS = set()
RAMP_RGBA = {}
for ramp_name, colors in PALETTE.items():
    RAMP_RGBA[ramp_name] = [hex_to_rgba(c) for c in colors]
    for c in colors:
        VALID_RGBS.add(hex_to_rgba(c)[:3])

def render_grid(grid, legend):
    if len(grid) != 32:
        raise ValueError(f"Expected 32 rows, got {len(grid)}")
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        if len(row) != 16:
            raise ValueError(f"Row {y} length is {len(row)}, expected 16: '{row}'")
        for x, ch in enumerate(row):
            if ch == '.':
                px[x, y] = (0, 0, 0, 0)
            else:
                if ch not in legend:
                    raise KeyError(f"Unknown legend key '{ch}' at ({x},{y})")
                px[x, y] = legend[ch]
    return img

def validate_sprite(img, sprite_id):
    if img.size != (16, 32):
        raise ValueError(f"{sprite_id}: Invalid dimensions {img.size}")
    px = img.load()
    for y in range(32):
        for x in range(16):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: Invalid RGB {(r, g, b)} at ({x},{y})")

def make_funeral_urn():
    # kuro: black ceramic urn & contact shadow
    # steel: pointed pewter lid
    # ibushi: broad gray mourning sash
    K = RAMP_RGBA["kuro"]
    S = RAMP_RGBA["steel"]
    I = RAMP_RGBA["ibushi"]
    legend = {
        'k': K[0], '1': K[1], '2': K[2], '3': K[3], '4': K[4], '5': K[5],
        's': S[0], 'a': S[1], 'b': S[2], 'c': S[3], 'd': S[4], 'e': S[5],
        'i': I[0], 'u': I[1], 'v': I[2], 'w': I[3], 'x': I[4], 'y': I[5],
    }
    grid = [
        "................", # 0
        ".......ss.......", # 1  Pointed finial tip
        "......sdds......", # 2
        "......secas.....", # 3
        ".....sddcbss....", # 4  Conical pewter lid slope
        "....sdedcbas....", # 5
        "...sddedcbaas...", # 6  3/4 top lid ellipse (top plane clearly visible)
        "...sdddcbbbas...", # 7
        "....sddccbas....", # 8  Pewter lid lower rim
        "..kk.k3421k.kk..", # 9  Curled handle tops + ceramic neck
        ".k34kk2321kk21k.", # 10 Upper handle arch
        ".k4k34543211k1k.", # 11 Top plane of ceramic shoulder
        ".k2k45543321k1k.", # 12 Broad shoulder in 3/4 view
        "..kk35433221kk..", # 13 Handle curl meets upper belly
        "...k34433221k...", # 14 Upper ceramic belly
        "..iiyxwvxyxwii..", # 15 Broad gray mourning sash - top edge & knot top
        "..iyxwvuvyxwui..", # 16 Sash middle & raised center knot
        "..ixwvuvwyxvuui.", # 17 Sash lower fold & knot base
        "...k2332uvwv1k..", # 18 Ceramic belly + hanging sash tails
        "...k2332uxwv1k..", # 19 Ceramic belly + sash tails
        "....k232uvwu1k..", # 20 Lower belly tapering + tails
        "....k232iu1i1k..", # 21 Sash tail tips
        ".....k232211k...", # 22 Taper to stem
        "......k2321k....", # 23 Narrow stem
        "......k2321k....", # 24 Stem
        ".....k234321k...", # 25 Flared narrow foot - top plane
        "....k23432211k..", # 26 Foot rim
        "....k12221111k..", # 27 Foot base
        "...k11kkkkkk11k.", # 28 Contact shadow + foot underside
        "....kkkkkkkkkk..", # 29 Soft opaque contact shadow
        "................", # 30
        "................", # 31
    ]
    return render_grid(grid, legend)

def make_mourning_veil_doll():
    # white: oversized white bonnet
    # cream: squat wax head and clasped pale hands
    # ink / asphalt: dark veil over face
    # kuro: bell-shaped black skirt
    W = RAMP_RGBA["white"]
    C = RAMP_RGBA["cream"]
    N = RAMP_RGBA["ink"]
    A = RAMP_RGBA["asphalt"]
    K = RAMP_RGBA["kuro"]
    legend = {
        'w': W[0], '1': W[1], '2': W[2], '3': W[3], '4': W[4], '5': W[5], '6': W[6],
        'c': C[0], 'd': C[2], 'e': C[4], 'f': C[5],
        'n': N[0], 'm': N[1], 'p': N[2], 'q': A[3],
        'k': K[0], 'a': K[1], 'b': K[2], 'g': K[3], 'h': K[4],
    }
    grid = [
        "................", # 0
        "....wwwwwwww....", # 1  Oversized white bonnet crown outline
        "...w45665543w...", # 2  Bonnet top plane (3/4 view)
        "..w4566665542w..", # 3  Bonnet top plane
        ".w356666655431w.", # 4  Bonnet top plane
        ".w345555544321w.", # 5  Bonnet front brim roll
        ".w234444433211w.", # 6  Bonnet brim front edge
        ".w12w433322w11w.", # 7  Bonnet side flaps framing inner hood
        "..wwnpqppmmnww..", # 8  Dark veil top over wax forehead
        "...wnqpedpmmn...", # 9  Dark veil mesh with wax face showing dimly underneath
        "...wnpeddcpmn...", # 10 Veiled wax face
        "....nmpddpmnn...", # 11 Lower veil + wax chin
        "....knnmmmnnk...", # 12 Veil lower ruffle over bodice
        "...kghggggbak...", # 13 Squat black bodice shoulders (3/4 top plane)
        "..kghcefeccbak..", # 14 Two pale wax hands clasped against front
        "..kgcffffffcbak.", # 15 Clasped wax hands fingers interlaced
        "..kgbceeddccbak.", # 16 Wrists & hands shadow over upper skirt
        "..kghggggggbbak.", # 17 Bell-shaped black skirt upper hip flare
        ".kghhggggggbbak.", # 18 Skirt flare (3/4 top-lit curve)
        ".kghhggggggbbak.", # 19 Skirt body with pleated shading
        ".kghgbggggbabak.", # 20 Skirt body pleats
        "kghhgbggggbabakk", # 21 Wide bell-skirt lower flare
        "kghhgbggggbabaak", # 22 Wide bell-skirt lower flare
        "kghhgbggggbabaak", # 23 Skirt near hem
        "kghggbggggbabaak", # 24 Skirt above ruffle
        "kgbggbgbbgbabaak", # 25 Skirt pleated hem top
        "kbbbbbbbbbbbaaak", # 26 Bell-skirt bottom border
        ".kaaaaaaaaaaaak.", # 27 Curved 3/4 hem base
        "..kkkkkkkkkkkk..", # 28 Contact shadow under skirt
        "...kkkkkkkkkk...", # 29 Soft contact shadow base
        "................", # 30
        "................", # 31
    ]
    return render_grid(grid, legend)

def make_witch_besom():
    # kuro: crooked black broom handle
    # red: two thick red bindings
    # brick / cha: wide fan of russet twigs
    K = RAMP_RGBA["kuro"]
    R = RAMP_RGBA["red"]
    B = RAMP_RGBA["brick"]
    C = RAMP_RGBA["cha"]
    legend = {
        'k': K[0], '1': K[1], '2': K[2], '3': K[3], '4': K[4], '5': K[5],
        'r': R[0], 'a': R[1], 'b': R[2], 'c': R[3], 'd': R[4],
        'w': B[0], 'u': B[1], 'v': B[2], 'x': B[3], 'y': B[4], 'z': B[5],
        'm': C[0], 'n': C[1], 'p': C[3], 'q': C[5],
    }
    grid = [
        "................", # 0
        ".........kkkk...", # 1  Hooked black handle top
        "........k4542k..", # 2  3/4 top plane of curved handle hook
        ".......k342k1k..", # 3  Hook curl tip on right
        ".......k342kkk..", # 4  Upper crooked shaft
        ".......k342k....", # 5  Shaft leaning left
        "......k342k.....", # 6  Crooked bend
        "......k342k.....", # 7
        ".......k342k....", # 8  Crook jogs right
        ".......k342k....", # 9
        "......k342k.....", # 10 Crooked shaft jogs back left
        "......k342k.....", # 11
        ".....k3431k.....", # 12 Lower handle entering broom head
        "....wxyzvxuw....", # 13 3/4 top crown of bundled russet twigs
        "...wxyzyxvuuw...", # 14 Top flare of russet twig bundle
        "...rcddcbaaar...", # 15 Thick red binding #1 (top ring)
        "...rbccbaaaar...", # 16 Thick red binding #1 (bottom edge)
        "..wxyzpqyxvuuw..", # 17 Russet twigs visible between bindings
        "..rcddccbaaaar..", # 18 Thick red binding #2 (top ring)
        "..rbcccbaaaaar..", # 19 Thick red binding #2 (bottom edge)
        "..wxyzyxvxvuuw..", # 20 Upper bristle fan (top-left lit)
        ".wxyzqyxvxvuunw.", # 21 Wide fan spreading outward
        ".wxyzyxvxvvuunw.", # 22 Textured russet twigs
        "wxyzqyxvxvpxuunw", # 23 Full 16px width russet twig fan
        "wxyzyxvxvvxvuunw", # 24 Layered twigs & dark crevices
        "wxyzyxwxvvwvuunw", # 25 Bristle splits
        "wxyxvxwxxvwvuunw", # 26 Jagged lower russet twigs
        "wxuwvxwvxuwukkkw", # 27 Twig tips resting on floor + shadow
        ".w.wuw.wu.kkkkk.", # 28 Individual twig tips + contact shadow
        "...kkkkkkkkkkk..", # 29 Ground contact shadow (3/4 ellipse)
        "....kkkkkkkkk...", # 30 Soft contact shadow base
        "................", # 31
    ]
    return render_grid(grid, legend)

def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-funeral-urn": make_funeral_urn(),
        "fa-mourning-veil-doll": make_mourning_veil_doll(),
        "fa-witch-besom": make_witch_besom(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(out_dir / f"{sprite_id}.png", format="PNG")

if __name__ == "__main__":
    main()