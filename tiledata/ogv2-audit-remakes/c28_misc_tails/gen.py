#!/usr/bin/env python3
"""1-Pass Carbon Medium generator for c28_misc_tails (6 final small-theme prop remakes).

Targets:
  1. ph-ogv2-obsidian.png                     (16x16) - Prehistoric volcanic glassy obsidian shards
  2. ph-ogv2-reeds.png                        (16x16) - Prehistoric wetland cattail & reed tuft
  3. sn-ogv2-smoke.png                        (16x32) - Snowy-village rising hearth chimney smoke wisp
  4. jb-ogv2-cav_moss.png                     (16x16) - Joseon cavern moss & lichen patch on damp stone
  5. jb-ogv2-in_dais_side_l.png               (16x16) - Joseon hanok/palace raised wooden dais left-edge
  6. bd-ogv2-pick-aqueduct-sewer-secret-door.png (16x32) - Beodeul moss-seamed aqueduct stone secret door
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            r = int(hx[1:3], 16)
            g = int(hx[3:5], 16)
            b = int(hx[5:7], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px = [(0, 0, 0, 0)] * (w * h)

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = col

    def draw_grid(
        self,
        grid: list[str],
        legend: dict[str, tuple[int, int, int, int]],
    ) -> None:
        assert len(grid) == self.h, f"Expected {self.h} rows, got {len(grid)}"
        for y, row in enumerate(grid):
            assert len(row) == self.w, f"Row {y} expected width {self.w}, got {len(row)}"
            for x, ch in enumerate(row):
                self.set(x, y, legend[ch])

    def save(self, name: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.px)
        out = OUT_DIR / name
        im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. ph-ogv2-obsidian.png (16x16)
# ---------------------------------------------------------------------------
def build_ph_obsidian() -> Path:
    c = Canvas(16, 16)
    P = {
        ".": (0, 0, 0, 0),
        "k": R["kuro"][0],       # #14121f deep obsidian outline
        "1": R["kuro"][1],       # #201e30 dark charcoal cleavage
        "2": R["kuro"][2],       # #2f2e42 mid-dark obsidian facet
        "n": R["navy"][0],       # #0e1030 deep glassy indigo recess
        "N": R["navy"][1],       # #181c4c dark indigo facet
        "M": R["navy"][2],       # #262e6c rich volcanic-glass indigo
        "K": R["kawara"][3],     # #51597c slate-indigo crystal bevel
        "I": R["navy"][4],       # #5a68a8 conchoidal lavender-indigo glint
        "L": R["navy"][5],       # #8690c4 icy-lavender facet arris
        "C": R["coolwhite"][3],  # #c4cad6 cool-silver razor edge
        "W": R["coolwhite"][5],  # #eef2f2 sharp specular fracture glint
        "a": R["asphalt"][1],    # #2a2838 shaded volcanic scoria gravel
        "A": R["asphalt"][2],    # #3a3848 mid volcanic gravel
        "B": R["ibushi"][2],     # #464558 sunlit scoria pebble top
        "d": R["soil"][1],       # #44282a warm volcanic ash clod
        "S": R["ink"][0],        # #1a1226 grounded shadow
        "p": R["pavement"][0],   # #2a2640 outer shadow edge
    }
    grid = [
        "......kk........",  # 0  apex of central obsidian blade
        ".....kWCk.......",  # 1  specular silver-white razor point
        "....kWLM1k......",  # 2  icy-lavender left bevel + dark right cleavage
        "....kLIMNnk.....",  # 3  3/4 glassy indigo facet plane
        "..kkkKMCNnk.kk..",  # 4  central arris glint + flanking shard tips
        ".kWCkKML1nkCL1k.",  # 5  left jutting shard (WC) + right shard (CL1)
        ".kLIMkM1InkLI21k",  # 6  internal conchoidal arc reflection (I)
        "..kM1nkN1nkKM1nk",  # 7  converging angular crystal bases
        "..k21kkWCLIkM1nk",  # 8  front 3/4 tabular obsidian flake top bevel
        "..ka1nkLIKM1k2ak",  # 9  broad 3/4 glassy top facet on front shard
        ".kBAa1kkMN1nkBAk",  # 10 scoria pebbles + stepped obsidian edge
        "kBAA2kkCLM1ka2kS",  # 11 lower flaking chip + volcanic gravel + shadow
        "kaa1dkaN11nka1SS",  # 12 shards rooted in dark scoria & ash clod
        ".kakkkAaaAkkkSSS",  # 13 irregular gravel rim + bottom-right shadow
        "..SSkkkkkkkkSSp.",  # 14 grounded contact shadow
        "....SSSSSSSSpp..",  # 15 crisp cast shadow tail
    ]
    c.draw_grid(grid, P)
    return c.save("ph-ogv2-obsidian.png")


# ---------------------------------------------------------------------------
# 2. ph-ogv2-reeds.png (16x16)
# ---------------------------------------------------------------------------
def build_ph_reeds() -> Path:
    c = Canvas(16, 16)
    P = {
        ".": (0, 0, 0, 0),
        "o": R["foliage"][0],    # #0e2024 deep reed root sheath shadow
        "1": R["foliage"][1],    # #163428 shaded inner emerald reed
        "2": R["foliage"][2],    # #204c2c mid-dark emerald blade
        "3": R["foliage"][3],    # #2f6a36 mid emerald reed blade
        "4": R["foliage"][4],    # #4b8c3c lit green reed blade
        "5": R["foliage"][5],    # #73b83e bright emerald-lime blade
        "6": R["foliage"][6],    # #a4d468 sunlit yellow-green blade tip
        "m": R["moss"][1],       # #3a4526 dark olive sedge base
        "M": R["moss"][2],       # #566432 mid olive stem
        "L": R["moss"][3],       # #768644 lit olive reed leaf
        "Y": R["moss"][4],       # #98a85e warm yellow-green arching blade
        "s": R["straw"][4],      # #cabe7c golden pollen spike tip
        "c": R["cedar"][4],      # #b88e5c sunlit velvety cattail highlight
        "w": R["wood"][4],       # #7e5536 velvety cigar-brown cattail body
        "b": R["wood"][3],       # #633f2e shaded brown cattail cylinder
        "d": R["wood"][1],       # #33202a dark brown cattail shadow edge
        "e": R["soil"][1],       # #44282a wet peat mud shadow
        "E": R["soil"][2],       # #604034 damp wetland mud tussock
        "t": R["teal"][0],       # #0c2a34 dark wetland water rim
        "g": R["glass"][2],      # #224868 shallow marsh water
        "G": R["glass"][4],      # #5490a8 marsh water ripple
        "R": R["glass"][5],      # #86b8c8 bright 3/4 water ripple glint
    }
    grid = [
        ".........s......",  # 0  tallest cattail golden spike tip
        ".....s..cwb..6..",  # 1  left spike tip + center-right cattail + high blade
        "..6..cw.cwbd.5..",  # 2  staggered velvety brown cattail heads 1 & 2
        "...5.cwbcwb.4...",  # 3  plump cylindrical cattail bodies + curving reeds
        ".6..4cwdbbd4.s..",  # 4  left fanning blade + 3rd cattail tip on right
        "..Y.34Md.34.cwb.",  # 5  3rd velvety cattail head leaning right
        "6..Y23M5623Lcwbd",  # 6  organic fanning yellow-green & emerald blades
        ".5.4Y24531MY3bbd",  # 7  layered front sunlit blades over shaded inner stems
        "..43L234213YL3M.",  # 8  woven olive & emerald sedge tuft
        ".Y421M342124LM34",  # 9  graceful drooping outer marsh blades
        "..321m231o132M2.",  # 10 dense reed tussock crown
        "..m21om21o12m1m.",  # 11 dark emerald/olive basal sheaths
        "..gmEemEemEem1gt",  # 12 damp peat mud root clump meeting marsh water
        ".tGRggEeeEeeggRt",  # 13 3/4 shallow puddle + flanking sky-glint ripples
        "..ttgGRGGGGRgtt.",  # 14 crisp 3/4 front water ripple ring
        ".....ttttttt....",  # 15 grounded dark marsh water rim
    ]
    c.draw_grid(grid, P)
    return c.save("ph-ogv2-reeds.png")


# ---------------------------------------------------------------------------
# 3. sn-ogv2-smoke.png (16x32)
# ---------------------------------------------------------------------------
def build_sn_smoke() -> Path:
    c = Canvas(16, 32)
    P = {
        ".": (0, 0, 0, 0),
        "H": R["cream"][6],      # #faf3dc warmest hearth-lit cream puff highlight
        "W": R["white"][6],      # #fcfaf4 crisp snow-lit cloud crest
        "K": R["kinari"][5],     # #f6ead8 warm cream-ivory billow
        "k": R["kinari"][4],     # #ecd6c6 warm rosy-cream inner puff
        "w": R["white"][5],      # #f2eeea soft warm-white cloud body
        "e": R["white"][4],      # #e4e0e2 neutral silver-cream puff
        "C": R["coolwhite"][5],  # #eef2f2 pale ice-white upper wisp
        "4": R["coolwhite"][4],  # #dde2e8 frosty pale-blue-grey cloud body
        "3": R["coolwhite"][3],  # #c4cad6 soft cool blue-grey mid-tone
        "2": R["coolwhite"][2],  # #a4acbe cool slate-lavender curl seam & soft rim
        "1": R["coolwhite"][1],  # #8088a0 shaded cool blue-grey underside rim
        "0": R["coolwhite"][0],  # #5c6480 deepest cool slate shadow tuck
        "m": R["kinari"][2],     # #b8a49e warm taupe-grey hearth throat swirl
        "n": R["white"][1],      # #9490a4 warm-cool transition shadow at flue
    }
    grid = [
        "............2C..",  # 0  faintest vanishing wisp at upper-right
        "...........2CW3.",  # 1  detached drifting frosty wisp
        "............231.",  # 2  soft cool underside of top wisp
        ".........224C...",  # 3  upper trailing smoke curl tip
        "........2CWW43..",  # 4  snow-bright crest on upper pale-blue puff
        ".......2CW44321.",  # 5  gentle upper-right wind drift
        ".......2443211..",  # 6  curling underside pocket
        "........2321....",  # 7  slender ribbon waist between puffs
        "......22CC42....",  # 8  upper-mid billowing cloudlet swells
        ".....2CWWK432...",  # 9  sunlit top-left lobe + faint warm cream trace
        "....2CWKww4431..",  # 10 rolling winter cloudlet body
        "....24wwe432321.",  # 11 internal C-curl crease showing 3D volume
        ".....2443212431.",  # 12 secondary right sub-lobe
        "......1221.1321.",  # 13 airy cleft separating mid & upper plumes
        ".....22KWw2.11..",  # 14 main hearth-warmed mid billow swells
        "...22HKWWw42....",  # 15 bright cream-white sunlit crest
        "..2HKWKww4432...",  # 16 full cozy billowing hearth cloud
        "..2Kwkwe432431..",  # 17 warm cream core cooling to pale blue-grey
        "..13wwe32124421.",  # 18 sculpted C-curl fold between rolling lobes
        "...123210.2w431.",  # 19 deep cool curl tuck + right drifting eddy
        ".....110.2Kww321",  # 20 warm-hearted eddy curling right
        "......22HKkw431.",  # 21 rising warm smoke stream feeding mid cloud
        "....22HKKkwe321.",  # 22 lower-mid warm cream-grey puff
        "...2HKKkkwe4310.",  # 23 rich hearth-lit cream heart
        "...2Kkwem32321..",  # 24 warm taupe-grey inner swirl + cool snow-air rim
        "...13eem21011...",  # 25 tucked curl above chimney throat puff
        "....12mn10......",  # 26 narrow swirling smoke neck
        "...2HKkmn1......",  # 27 dense nascent puff emerging from chimney pot
        "...2Kkwem21.....",  # 28 cozy wood-smoke glow at base
        "....1mwen10.....",  # 29 tapering smoke stem
        ".....1mn21......",  # 30 slender chimney flue exit
        ".....1n21.......",  # 31 4px tapered base wisp
    ]
    c.draw_grid(grid, P)
    return c.save("sn-ogv2-smoke.png")


# ---------------------------------------------------------------------------
# 4. jb-ogv2-cav_moss.png (16x16)
# ---------------------------------------------------------------------------
def build_jb_cav_moss() -> Path:
    c = Canvas(16, 16)
    P = {
        ".": (0, 0, 0, 0),
        "S": R["ink"][0],        # #1a1226 cavern floor contact shadow
        "k": R["kuro"][0],       # #14121f deep damp rock crevice
        "o": R["foliage"][0],    # #0e2024 deep pine-moss outline
        "m": R["moss"][0],       # #232a1c dark olive-moss outline
        "p": R["midori"][1],     # #1c3638 deep cavern pine moss shadow
        "P": R["midori"][2],     # #2a4e48 damp blue-pine cavern moss
        "1": R["foliage"][1],    # #163428 dark emerald-pine moss
        "2": R["foliage"][2],    # #204c2c rich pine-green moss
        "M": R["moss"][1],       # #3a4526 shaded olive moss
        "N": R["moss"][2],       # #566432 mid mossy olive cushion
        "O": R["moss"][3],       # #768644 sunlit mossy olive
        "4": R["foliage"][4],    # #4b8c3c fresh emerald moss tuft
        "5": R["foliage"][5],    # #73b83e bright lime-moss cushion
        "C": R["foliage"][6],    # #a4d468 bright chartreuse tuft highlight
        "L": R["moss"][4],       # #98a85e warm chartreuse-olive velvet
        "l": R["midori"][6],     # #a8c49a pale seafoam cavern lichen rosette
        "D": R["midori"][7],     # #d0dcb8 glistening cave-dew highlight
        "r": R["kawara"][1],     # #2a2c4a wet dark cavern slate shadow
        "R": R["ibushi"][2],     # #464558 damp cavern stone shaded face
        "G": R["ibushi"][3],     # #5f5f70 damp cavern stone mid-face
        "g": R["ibushi"][4],     # #7c7d88 3/4 wet stone nub catch-light
    }
    grid = [
        "................",  # 0
        ".....oooo.......",  # 1  upper moss hummock crown
        "...oo5CD5ooo....",  # 2  chartreuse cushion crest + glistening dew (D)
        "..o5CL542oOLoo..",  # 3  sunlit upper-left tuft + right olive cushion
        ".o5LO421pollNOo.",  # 4  deep pine cleft + pale seafoam lichen rosette (ll)
        ".oO421po5CLDlNMo",  # 5  lush central-right chartreuse & dew-specked lobe
        "oOL542po55LO21Mo",  # 6  layered pillowy moss cushions draping 3/4 rock
        "oN421Po4C542pP1o",  # 7  bright front-center tuft + deep damp pine pocket
        "omM1kgGo5421pggk",  # 8  wet grey-slate stone nub peeking under moss lip
        ".okgGGR1o21poGRk",  # 9  hanging moss tendrils dripping over damp stone
        ".oOLmRrkMo1pRRrk",  # 10 dark rock crevice (k) + lower-left moss pad
        "o5CLNoRrkMmpRrrS",  # 11 vibrant front-left chartreuse tuft + wet slate
        "oMN21morrrkorrSS",  # 12 damp cavern rock base & mossy fringe
        ".oommmkkkrkkkSSS",  # 13 grounded rock/moss rim + opaque cavern shadow
        "...SSSSS.SSSSS..",  # 14 bottom-right contact shadow
        "................",  # 15
    ]
    c.draw_grid(grid, P)
    return c.save("jb-ogv2-cav_moss.png")


# ---------------------------------------------------------------------------
# 5. jb-ogv2-in_dais_side_l.png (16x16)
# ---------------------------------------------------------------------------
def build_jb_in_dais_side_l() -> Path:
    c = Canvas(16, 16)
    P = {
        "s": R["darkwood"][0],   # #140c14 subtle floor underside shadow & carved recess
        "d": R["darkwood"][1],   # #22141c deep overhang shadow under timber lip
        "w": R["wood"][1],       # #33202a dark chestnut outer lip & frame edge
        "2": R["wood"][2],       # #4a2e2c recessed skirt frame & mortise groove
        "3": R["wood"][3],       # #633f2e carved molding bevel & tenon peg
        "c": R["cha"][2],        # #5a2e33 warm recessed wooden apron panel
        "C": R["cha"][4],        # #95593f sunlit stub-post & carved relief rim
        "B": R["cedar"][6],      # #e6c898 gleaming beveled timber lip (janggwiteul)
        "L": R["cedar"][5],      # #d2ac78 warm sunlit border timber edge
        "E": R["cedar"][4],      # #b88e5c planed perimeter beam top surface
        "f": R["floorwood"][2],  # #804818 polished chestnut plank joinery seam
        "F": R["floorwood"][3],  # #a4662c warm chestnut floor plank mid-tone
        "P": R["floorwood"][4],  # #c48a48 polished chestnut plank lit grain
        "H": R["floorwood"][5],  # #dcb070 waxed wood catch-light along seam
        "K": R["cha"][5],        # #b47a4c rich amber-chestnut grain accent
    }
    grid = [
        "wwC3wBL2HPPPfHPF",  # 0  stub post + beveled lip (BL) + waxed maru planks
        "wwC3wBEfPPKFfPKF",  # 1  polished chestnut grain + staggered plank seam
        "sw2dwBEfPKFFfKFF",  # 2  floor shadow (s) + recessed apron top molding
        "s2Cdw332ffffffff",  # 3  tenon peg (33) + donggwiteul cross-joist seam
        "s2sdwBL2HPPfHPPK",  # 4  carved ansang hollow (s) + overhanging lip
        "s2cdwBEfPKFfPPKF",  # 5  warm recessed skirt panel (c) + chestnut planks
        "sw3dwBEfKFFfPKFF",  # 6  carved apron lower sill molding
        "wwC3wLE23fffffff",  # 7  middle stub post (dongjaju) + cross-joist seam
        "wwC3wBL2HPPPfHPF",  # 8  stub post + sunlit beveled timber lip
        "sw2dwBEfPPKFfPKF",  # 9  second recessed wooden apron bay
        "s2CdwBEfPKFFfKFF",  # 10 carved inner relief frame (C)
        "s2sdw332ffffffff",  # 11 carved ansang recess + tenon joinery seam
        "s2cdwBL2HPPfHPPK",  # 12 recessed wooden skirt + waxed plank highlight
        "sw3dwBEfPKFfPPKF",  # 13 apron lower bevel + chestnut floor planks
        "wwC3wBEfKFFfPKFF",  # 14 lower corner/mid stub post
        "ww32wLE23fffffff",  # 15 clean modular joinery seam at bottom edge
    ]
    c.draw_grid(grid, P)
    return c.save("jb-ogv2-in_dais_side_l.png")


# ---------------------------------------------------------------------------
# 6. bd-ogv2-pick-aqueduct-sewer-secret-door.png (16x32)
# ---------------------------------------------------------------------------
def build_bd_aqueduct_secret_door() -> Path:
    c = Canvas(16, 32)
    P = {
        "S": R["ink"][0],        # #1a1226 hairline secret-door gap, keyhole & shadow
        "o": R["stone"][0],      # #2b203f dark stone back edge & arch seam
        "1": R["pavement"][1],   # #403a56 deep mortar & lintel overhang shadow
        "2": R["concrete"][1],   # #544c68 damp cool mortar joint
        "3": R["stone"][2],      # #6d6363 weathered damp lower harbor stone
        "c": R["concrete"][2],   # #706a80 cool harbor slate-ashlar block
        "4": R["stone"][3],      # #928484 mid Beodeul cut-stone face
        "C": R["concrete"][3],   # #908a94 cool grey-taupe ashlar block
        "f": R["flagstone"][3],  # #7e7c68 warm-olive weathered harbor block
        "5": R["stone"][4],      # #aa9a94 lit upper-left ashlar block
        "6": R["stone"][5],      # #c4b8ac sunlit 3/4 lintel/sill plane & keystone
        "7": R["concrete"][5],   # #cdc8ba bright 3/4 coping stone lip
        "8": R["concrete"][6],   # #e6e2d0 peak beveled lintel catch-light
        "m": R["moss"][0],       # #232a1c dark damp moss tuck
        "M": R["moss"][1],       # #3a4526 shaded aqueduct moss
        "N": R["moss"][2],       # #566432 mid damp moss patch
        "L": R["moss"][3],       # #768644 sunlit moss tuft on mortar seam
        "H": R["moss"][4],       # #98a85e bright moss highlight
        "g": R["foliage"][2],    # #204c2c deep wet emerald-moss accent
        "t": R["teal"][1],       # #144a50 damp aqueduct mineral seepage
        "i": R["steel"][1],      # #30303f dark forged iron escutcheon shadow
        "I": R["steel"][2],      # #484a58 concealed iron hinge pin
        "R": R["steel"][4],      # #848a92 ancient iron pull-ring lit arc
        "G": R["steel"][5],      # #a8aeb0 cold metallic glint on iron ring
        "r": R["cha"][2],        # #5a2e33 subtle rust drip below iron ring
    }
    grid = [
        "oooo1oooooo1oooo",  # 0  back edge of 3/4 aqueduct stone wall lintel
        "7765266665526554",  # 1  sunlit 3/4 top plane of 3 heavy coping stones
        "6mLN265554425543",  # 2  damp moss cushion on left capstone
        "6NL6255444325443",  # 3  3/4 top stone coping depth
        "8877688777667765",  # 4  crisp overhanging front lintel bevel lip
        "1111211111121111",  # 5  deep shadow under overhanging stone lintel
        "5542542762543254",  # 6  carved arch voussoirs + central keystone (76)
        "54mHLN2652432243",  # 7  mossy left spandrel + keystone lower bevel
        "222mNooSSoo32222",  # 8  arched secret-door crown hairline seam (ooSSoo)
        "5542o5542C4S2543",  # 9  recessed arched slab steps out to 10px width
        "543o55442CC3S43c",  # 10 left hairline seam (o) & right shadow gap (S)
        "43co44332c33S3c2",  # 11 weathered Beodeul cut-stone ashlar course
        "222o222mNM22S432",  # 12 subtly offset mortar course + creeping moss
        "554I654mLN54S222",  # 13 concealed left iron hinge pin (I) + moss seam
        "543o5443gM43S543",  # 14 damp emerald-olive moss in vertical block joint
        "43co4433243cS43c",  # 15 coursed cut-stone face
        "222o2mHLiSi2S3c2",  # 16 moss tuft veiling recessed keyhole head (iSi)
        "544o5NLgiSi4S222",  # 17 ancient keyhole slot beside damp moss patch
        "543o43NmGRi3S543",  # 18 forged iron pull-ring catching cold glint (G)
        "43co4332RSi3S43c",  # 19 hollow iron ring loop over recessed stone pocket
        "3c2o33c2iRifS3c2",  # 20 lower arc of ancient iron ring
        "222o22222r22S222",  # 21 mortar joint with 1px rust stain (r) below ring
        "543I5432f43cS432",  # 22 lower concealed iron hinge pin (I) + flagstone
        "43co4332c332S3c2",  # 23 lower weathered harbor stone blocks
        "3c2o33mLN3mNS321",  # 24 damp sewer moss patches creeping upward
        "222o2mNLgMNMSS22",  # 25 moss-seamed lower mortar joint
        "43co3NLg32t3S321",  # 26 damp mineral seepage (t) near sill
        "321oSSSSSSSSt211",  # 27 dark bottom clearance gap under secret slab
        "7656776665566654",  # 28 3/4 projecting beveled stone threshold sill top
        "5434154143144432",  # 29 threshold front riser with subtle scrape grooves
        "2tM2111211121Mt1",  # 30 damp aqueduct base corners with moss & seepage
        "ooSSSSSSSSSSSSoo",  # 31 grounded threshold contact shadow
    ]
    c.draw_grid(grid, P)
    return c.save("bd-ogv2-pick-aqueduct-sewer-secret-door.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    outputs = [
        build_ph_obsidian(),
        build_ph_reeds(),
        build_sn_smoke(),
        build_jb_cav_moss(),
        build_jb_in_dais_side_l(),
        build_bd_aqueduct_secret_door(),
    ]
    for p in outputs:
        print(f"Wrote {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
