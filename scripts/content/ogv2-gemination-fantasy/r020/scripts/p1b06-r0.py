import os
import sys
from PIL import Image

PALETTE_RAMPS = {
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


ALLOWED_RGB = set()
RAMP = {}
for rname, hex_list in PALETTE_RAMPS.items():
    RAMP[rname] = [hex_to_rgba(h) for h in hex_list]
    for c in RAMP[rname]:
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
            if ch == ".":
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = cmap[ch]
    return img


def validate_image(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError("Image must be RGBA")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Illegal RGB {(r, g, b)} at ({x}, {y})")


def build_timber_wedges():
    # Three oversized oak wedges in a stepped pile:
    # W1 (bottom-left), W3 (bottom-right), W2 (top-center stepped above both).
    # Pale sloping oak tops (cedar/cha highlights) and dark battered square ends facing viewer (wood/darkwood).
    cmap = {
        "s": RAMP["ink"][0],       # ground contact shadow
        "o": RAMP["wood"][0],      # dark oak outline (#1e1420)
        "d": RAMP["darkwood"][1],  # deep battered crack / recess (#22141c)
        "b": RAMP["wood"][1],      # dark battered butt face (#33202a)
        "m": RAMP["wood"][2],      # mid-dark battered butt face (#4a2e2c)
        "w": RAMP["wood"][3],      # battered end lighter bruise/ring (#633f2e)
        "g": RAMP["wood"][4],      # shaded side / lower slope (#7e5536)
        "c": RAMP["cedar"][3],     # mid oak grain (#9a7048)
        "t": RAMP["cedar"][4],     # warm pale slope (#b88e5c)
        "p": RAMP["cedar"][5],     # pale sloping top (#d2ac78)
        "h": RAMP["cedar"][6],     # bright top-left highlight (#e6c898)
    }

    grid = [
        "...........oooooooo.............",
        "..........ohpppppppo............",
        ".........ohpttttttcgo...........",
        "....ooooohppttccccggoo..........",
        "...ohpppopptttcccggggoooooooo...",
        "..ohptttopppptttcggggohppppppo..",
        "..optttccoooooooooooooptttttcgo.",
        ".ohptttccobmwmbbmdboohptttcccgo.",
        ".opttttccoobbbmdbbboopttttcccgo.",
        ".oooooooooobmwmbdbbooptttccccgo.",
        ".obmdbbmbboooooooooooptttcccggo.",
        ".obbbmwmbboohppptttcooooooooooo.",
        ".obmbdbbbboossssssssobmwmbbmdbo.",
        ".obwmbmbbbosssssssssobbbmdbbbbo.",
        ".oooooooooosssssssssobmbbmwmbbo.",
        "..ssssssssss........sooooooooo..",
    ]
    return render_grid(grid, cmap)


def build_slack_chain_heap():
    # Five oversized iron links folded into a low heap:
    # Link 1 (back-left), Link 2 (back-right), Link 3 (front-left),
    # Link 4 (tilted across the top), Link 5 (broad rust-red link open to view at the front).
    cmap = {
        "x": RAMP["asphalt"][0],   # contact shadow (#1c1a2c)
        "k": RAMP["steel"][0],     # dark iron outline (#1c1c2c)
        "1": RAMP["steel"][1],     # iron deep shadow (#30303f)
        "2": RAMP["steel"][2],     # iron mid-dark (#484a58)
        "3": RAMP["steel"][3],     # iron mid (#646874)
        "4": RAMP["steel"][4],     # iron light (#848a92)
        "5": RAMP["steel"][5],     # iron bright highlight (#a8aeb0)
        "r": RAMP["brick"][0],     # rust-red link outline (#2e1830)
        "a": RAMP["brick"][1],     # rust deep shadow (#4a2236)
        "b": RAMP["brick"][2],     # rust dark front (#6b2c2b)
        "c": RAMP["brick"][3],     # rust rich red (#893437)
        "d": RAMP["brick"][4],     # rust mid-bright top (#a8503e)
        "e": RAMP["brick"][5],     # rust warm highlight (#c47452)
        "f": RAMP["rooftile"][4],  # bright orange-rust glint (#c67832)
    }

    grid = [
        "............kkkkkkkk............",
        "...........k45554321k...........",
        ".....kkkkkk45432kkkk2k..........",
        "....k45543k43kk1k344k2kkkkk.....",
        "...k453211k43k12k454k2k4543k....",
        "...k32kkkkk32kkkk321k1k32kkk2k..",
        "...k21k112k345554321kk11k11k32k.",
        "..kk21kkkkk12233221kkkkkkkkk32k.",
        ".k45432111kkkkkkkkkrrrrrrrrk21k.",
        ".k543kkkk21krfeddccr454321k11kx.",
        ".k32k1111k2refdcbbar321111kkkx..",
        ".k32kkkkkk1redbrrrrrrddccbarxx..",
        ".k23443321kredrxx11xkrbbbaarx...",
        "..k1222211krecrrrrrrrrdcbaarx...",
        "...kkkkkkkxxrbccddddccbbbarxx...",
        "....xxxxxxxxxrrrrrrrrrrrrrxx....",
    ]
    return render_grid(grid, cmap)


def build_bootprint():
    # Two staggered boot impressions denting a low patch of ochre mud:
    # Left print higher-left (x=4..15, y=3..9), right print staggered lower-right (x=16..27, y=6..12).
    # Each has a separate heel hollow on left, raised arch bridge, broad squared toe on right,
    # and a raised wet rim along the near (bottom) edge of the prints and mud patch.
    cmap = {
        "o": RAMP["soil"][0],      # dark mud outline & contact shadow (#2a1a24)
        "d": RAMP["soil"][1],      # deepest wet boot hollow shadow (#44282a)
        "s": RAMP["soil"][2],      # shaded mud front wall / hollow floor (#604034)
        "e": RAMP["cha"][3],       # rich damp brown-ochre wall (#77423a)
        "m": RAMP["cha"][4],       # mid ochre mud (#95593f)
        "y": RAMP["yellow"][2],    # ochre mud base top (#aa8024)
        "g": RAMP["cha"][5],       # warm ochre mud surface (#b47a4c)
        "l": RAMP["yellow"][3],    # lit ochre rim (#d4ac38)
        "w": RAMP["yellow"][4],    # raised wet rim highlight (#ecd060)
        "h": RAMP["cream"][6],     # wet specular glint on near rim (#faf3dc)
    }

    grid = [
        "......oooooooooooo..............",
        "...oooyyllggggyyygooooo.........",
        "..oyylggggmmmmgyyyyllggoooooo...",
        ".oylggoooooooooogyyggggllllggo..",
        ".oylgodddomoodddogyyggggggggmyo.",
        ".oylgodssomosssdoggyyggggmmmmyo.",
        ".oylgodssomosssdogoooooooooogyo.",
        ".oylggeeeoyoeeeeogodddomoodddoyo",
        ".oymmwwwwhwwwhwwwgodssomosssdomo",
        ".oommmmmmmmmgyyyygodssomosssdomo",
        "..osssmmmmmmmyyyyggeeeoyoeeeeomo",
        "...ooosssssmmyyyyggwwwwhwwwhwwmo",
        "......oooooosmmmmmmmmmmmmmmmmyo.",
        "...........oossssssmmmmmmmmmsoo.",
        ".............oooooosssssssssso..",
        "...................oooooooooo...",
    ]
    return render_grid(grid, cmap)


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-timber-wedges": build_timber_wedges(),
        "fa-slack-chain-heap": build_slack_chain_heap(),
        "fa-lost-expedition-bootprint": build_bootprint(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, 32, 16)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()