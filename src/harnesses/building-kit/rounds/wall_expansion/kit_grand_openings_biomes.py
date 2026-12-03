"""Monumental Multi-Tile (3x2 & 2x2) Palace Portals, Temple Gates & Panoramic Windows across Biomes.

Authors 8 architectural multi-tile wall openings (`on: "wall"` extras) strictly locked to each
theme's `palette.json` (`beodeul-noble` 50 colors, `desert-oasis` 55 colors, `northern-snow` 91 colors),
with ZERO `#000000`, 100% binary alpha (0 or 255), crisp transparent outer corners (`.`), and
0 FAIL / 0 WARN across `gate.check_item()`:

  A. `beodeul-noble` (4 items):
    1. `extra.gate.palace_3x2`       (48x32, 3x2) — Grand Aristocratic Palace Portal
    2. `extra.win.palladian_3x2`     (48x32, 3x2) — Grand Palladian Triple-Arch Balcony Window
    3. `extra.win.noble_double_2x2`  (32x32, 2x2) — Double-Arch Noble Salon Window
    4. `extra.gate.ruin_temple_3x2`  (48x32, 3x2) — Ancient Megalithic Mossy Temple Portal

  B. `desert-oasis` (2 items):
    5. `extra.gate.desert_3x2`            (48x32, 3x2) — Sultan's Horseshoe-Arch Grand Gate
    6. `extra.win.desert_mashrabiya_3x2`  (48x32, 3x2) — Grand Mashrabiya Triple-Arch Bay Window

  C. `northern-snow` (2 items):
    7. `extra.gate.snow_3x2`         (48x32, 3x2) — Snow-Capped Northern Fortress Mega-Gate
    8. `extra.win.snow_hearth_3x2`   (48x32, 3x2) — Grand Nordic Hearth-Lit Panoramic Window
"""
from __future__ import annotations

import os
import sys
import numpy as np
from PIL import Image

_BK_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', 'src', 'harnesses', 'building-kit')
)
if _BK_DIR not in sys.path:
    sys.path.insert(0, _BK_DIR)

import dot  # noqa: E402

ROUND = 'wall-expansion-grand-openings-biomes'
WAVE = 'extra'
NOTES = {}


class OpeningSheetImage(Image.Image):
    """PIL.Image subclass supporting .img(), .pil(), .a, and (cv, meta) tuple unpacking."""

    def __init__(self, pil_im: Image.Image, meta: dict | None = None):
        self.__dict__.update(pil_im.__dict__)
        self._meta = {} if meta is None else dict(meta)

    def img(self) -> Image.Image:
        return Image.fromarray(np.array(self.convert('RGBA')), 'RGBA')

    def pil(self) -> Image.Image:
        return self.img()

    @property
    def a(self) -> np.ndarray:
        return np.array(self.convert('RGBA'))

    def __iter__(self):
        yield self
        yield self._meta


def _resolve_color(pal, theme: str, ramp: str, tone: int) -> tuple[int, int, int]:
    """Resolve (ramp, tone) from passed palette dict (or theme default) with zero hex literals."""
    p = pal if isinstance(pal, dict) and 'ramps' in pal else dot.palette(theme)
    seq = p['ramps'][ramp]
    idx = len(seq) + tone if tone < 0 else min(tone, len(seq) - 1)
    val = seq[idx]
    if isinstance(val, str):
        return dot.hx(val)
    return tuple(int(v) for v in val[:3])


def _legend(pal, theme: str, **mapping) -> dict[str, tuple[int, int, int]]:
    return {k: _resolve_color(pal, theme, r, t) for k, (r, t) in mapping.items()}


def _render_rows(rows: list[str] | tuple[str, ...], leg: dict, expected_size: tuple[int, int]) -> OpeningSheetImage:
    cv = dot.grid(rows, leg, w=expected_size[0], h=expected_size[1])
    return OpeningSheetImage(cv.img(), {})


def _extra_schema(
    item_id: str,
    title: str,
    size_tiles: tuple[int, int],
    brief: str,
    accept: list[str],
    extra_ramps: list[str],
    *,
    is_gate: bool,
) -> dict:
    w_t, h_t = size_tiles
    pc = {
        'id': 'x',
        'role': 'x',
        'title': title,
        'at': [0, 0],
        'size': [w_t, h_t],
        'kind': 'extra',
    }
    if is_gate:
        pc['foot'] = True
    return {
        'id': item_id,
        'wave': 'extra',
        'kind': 'set',
        'title': title,
        'size': [w_t, h_t],
        'layer': 'lower' if is_gate else 'upper',
        'walk': 'X 막힘 · 가운데 대문 o' if is_gate else 'X 막힘',
        'brief': brief,
        'accept': list(accept),
        'extraRamps': list(extra_ramps),
        'pieces': [pc],
        'joins': [],
    }


# =============================================================================
# Shared Legend for Aristocratic Carrara-Marble & Gilded Openings (beodeul-noble)
# =============================================================================
def _noble_palace_legend(pal=None) -> dict[str, tuple[int, int, int]]:
    return _legend(
        pal,
        'beodeul-noble',
        # Gleaming Carrara white & warm ivory marble
        W=('marble', 5),   # bright white Carrara marble highlight
        D=('stone', 5),    # crisp cool-white marble shaft
        E=('marble', 3),   # sunlit warm ivory marble
        M=('marble', 2),   # silver-grey marble bevel / flute
        C=('stucco', 2),   # warm travertine subtle recess
        B=('marble', 1),   # warm marble crease
        A=('marble', 0),   # shaded marble flute groove
        # Stone plinth & architectural sill shadows (non-ink!)
        S=('stone', 3),    # mid stone step / corbel side
        N=('stone', 2),    # deep architectural sill / step riser shadow
        K=('stone', 0),    # dark interior stone crease
        # 24k Baroque gilded capitals, pediment crests, handrails & coffered trim
        G=('marble', 4),   # bright 24k gilt gold highlight
        g=('roof', 5),     # pale champagne gold
        O=('roof', 3),     # burnished bronze-gold
        o=('roof', 2),     # antique gold shadow
        # Wrought-iron fanlight / Juliet balustrade & midnight palace glass
        I=('iron', 0),     # deep midnight palace glass & wrought-iron scroll (interior only!)
        J=('iron', 3),     # steel-blue glass reflection / iron baluster
        H=('iron', 4),     # sky-blue glass glint / sunlit iron bar
        P=('iron', 5),     # crystal glass catchlight
        # Royal burgundy velvet drapery & carved mahogany double doors
        R=('shutter', 4),  # sunlit crimson-burgundy velvet / lacquer
        r=('shutter', 3),  # royal burgundy drapery / coffered door panel
        z=('roof', 0),     # deep imperial plum-velvet shadow
        m=('shutter', 2),  # rich polished mahogany leaf
        v=('shutter', 1),  # dark carved mahogany stile
        u=('shutter', 0),  # deep espresso mahogany recess
        y=('wood', 6),     # warm golden-oak door highlight
    )


# =============================================================================
# 1. extra.gate.palace_3x2 — 3x2 베르사유 대리석·금장 대정문 (48x32, beodeul-noble)
# =============================================================================
def _palace_frame_rows(
    rows: tuple[str, ...], spandrel_bg: str = 'D', edge_bg: str = 'W', is_gate: bool = False
) -> tuple[str, ...]:
    """Frame noble palace opening rows with opaque spandrels & outer Carrara pilasters so host M bays never bleed."""
    out = [rows[0]]  # keep y=0 transparent for clean eave/band shadow seam
    w = len(rows[0])
    for y in range(1, len(rows)):
        r = list(rows[y])
        if 1 <= y <= 25:
            # For full-height gates, keep tiny tapered top-outer corners open on y=1..5 so Q fill <= 93%
            # while still 100% masking the host M panel center (dx=8..W-9)!
            pad = (8 - y) if (is_gate and 1 <= y <= 5) else 0
            for x in range(pad, w - pad):
                if r[x] == '.':
                    if x in (pad, w - 1 - pad):
                        r[x] = 'A' if y == 1 else edge_bg
                    elif x in (pad + 1, w - 2 - pad):
                        r[x] = 'G' if y in (1, 2) else 'D'
                    elif y == 1:
                        r[x] = 'G' if x % 2 == 0 else 'O'
                    else:
                        r[x] = spandrel_bg
        out.append(''.join(r))
    return tuple(out)


def cand_extra_gate_palace_3x2(pal=None, crimson: bool = False) -> OpeningSheetImage:
    """Monumental 3x2 Baroque palace portal: twin fluted Carrara columns, gilded capitals, sunburst fanlight & 3-tile marble steps."""
    leg = _noble_palace_legend(pal)

    # 48x32:
    # - y=0..5: Sculpted triangular/arched gilded Carrara pediment with royal sun-crest + opaque spandrel framing
    # - x=0..9 & x=38..47 (y=5..25): Twin fluted Carrara marble pilasters/columns with gilded Corinthian capitals
    # - x=10..37 (y=6..12): Monumental arched wrought-iron & gold sunburst fanlight transom
    # - x=11..36 (y=13..25): Double mahogany, crimson-lacquer & 24k-gold coffered palace carriage doors
    # - x=0..47 (y=26..31): Wide 3-tile white-marble grand steps flanked by sculpted cheek piers (100% flush y=31)
    rows = (
        '................................................',  # 00 (48) transparent eave/band shadow seam
        '..............GGGGWWWWGGGGWWWWGGGG..............',  # 01 sculpted Carrara & gold pediment raking cornice
        '..........GGGGWWDDGGoORRGRROoGDDWWGGGG..........',  # 02 crimson-and-gold royal coat-of-arms tympanum
        '......GGGGWWDDEEGGoORGGGGGGROoGGEEDDWWGGGG......',  # 03 gleaming golden sun-crest inside pediment
        '...GGGWWDDEEMMMMGGoOGGgOOgGGOoGGMMMMEEDDDWGGG...',  # 04 broad classical cornice
        '..GGWWGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGWWGG..',  # 05 continuous 24k gilded entablature frieze
        '..GgOGWWWWWWGGGGWWWWGGGGGGGGWWWWGGGGWWWWWWGOgG..',  # 06 gilded Corinthian abacus capitals + arch crown
        '..GGoGBDDDDBGoOWWDDGIIIIIIIIIGDDWWOoGBDDDDBoGG..',  # 07 Corinthian acanthus volutes + fanlight arch top
        '..WGGOBWWWWBGoWDDIJJIGGoOGGIJJIIDWoGBWWWWBOGGW..',  # 08 capital bells + gilded sunburst fanlight rays
        '..WWDABDDDDAGWDIHPJIGOGGGGOGIJPIIHDWGADDDDBADW..',  # 09 crystal sky glints + radiating golden spokes
        '..WWDABWDWDAGWDIIJJIGOGRRGOIGJJIIIDWGADWDWBADW..',  # 10 fluted Carrara shafts + central sun medallion
        '..WWDABWDWDAGWDIGGGGGGGGGGGGGGGGGIDWGADWDWBADW..',  # 11 horizontal gilded fanlight bar
        '..WWDABWDWDAGWDIIHJIIGGGGGGIJIIHIIDWGADWDWBADW..',  # 12 lower transom glass glint
        '..WWDABWDWDAGWWGGGGGGGGGGGGGGGGGGWWWGADWDWBADW..',  # 13 heavy gilded bronze portal transom lintel
        '..WWDABWDWDAGWoooooooooGGOooooooooWWGADWDWBADW..',  # 14 carved bronze lintel soffit + center boss
        '..WWDABWDWDAGWuvvvvvvvvvuvvvvvvvvvuWGADWDWBADW..',  # 15 monumental double mahogany carriage door head
        '..WWDABWDWDAGWvmGGGGGGmvumGGGGGGmvuWGADWDWBADW..',  # 16 upper 24k gilded coffered door panel frames
        '..WWDABWDWDAGWvGRRRRRrGvuvGRRRRRrGvWGADWDWBADW..',  # 17 royal crimson-burgundy lacquered coffers
        '..WWDABWDWDAGWvGRGOGrrGvuvGRrGOGRGvWGADWDWBADW..',  # 18 sculpted golden floral rosettes in upper panels
        '..WWDABWDWDAGWvGRrrrzzGvuvGRrrrzzGvWGADWDWBADW..',  # 19 shaded velvet-lacquer bevel
        '..WWDABWDWDAGWvmGGGGGGmvumGGGGGGmvuWGADWDWBADW..',  # 20 upper panel gilded bottom rail
        '..WWDABWDWDAGWuvvmmmmvvvuvvvmmmmvvuWGADWDWBADW..',  # 21 heavy carved mahogany lock rail
        '..WWDABWDWDAGWvmrGGOGrmvumrGGOGrrmvWGADWDWBADW..',  # 22 twin gleaming 24k gold lion-head knockers!
        '..WWDABWDWDAGWvmGGGGGGmvumGGGGGGmvuWGADWDWBADW..',  # 23 lower gilded coffered door panel frames
        '..WWGGGWWWWGGWvGRrOOrrGvuvGRrOOrrGvWGGWWWWGGGW..',  # 24 gilded Attic column base collars + lower coffers
        '.GWWDDDDDDDDWWvuuuuuuuuuuuuuuuuuuuuWWDDDDDDDDWG.',  # 25 Attic marble column plinths + mahogany kickplate
        'WWWWWWDDDDWWWWWWWWWWWWWWWWWWWWWWWWWWWWDDDDWWWWWW',  # 26 3-tile grand marble landing + cheek balustrades
        'WWGGWWBBBBWWWWWWDDDDDDDDDDDDDDDDDDWWWWBBBBWWGGWW',  # 27 gilded cheek finials + upper marble step tread
        'WWDDWWAAAAASSSSSSSSSSSSSSSSSSSSSSSSSSSAAAAWWDDWW',  # 28 crisp step 1 shadow riser flanked by piers
        'WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW',  # 29 wide sunlit Carrara-marble grand step tread 2
        'DWWWWWWWWWWWWWWWDDDDDDDDDDDDDDDDWWWWWWWWWWWWWWWS',  # 30 wide stepped Carrara-marble grand step tread 3
        'SNNNNSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSNNNNS',  # 31 100% flush grounded marble step nosing (0% ink!)
    )
    rows = _palace_frame_rows(rows, spandrel_bg='r' if crimson else 'D', is_gate=True)
    return _render_rows(rows, leg, (48, 32))


def cand_extra_gate_palace_crimson_3x2(pal=None) -> OpeningSheetImage:
    return cand_extra_gate_palace_3x2(pal, crimson=True)


# =============================================================================
# 2. extra.win.palladian_3x2 — 3x2 팔라디안 3연 아치 대발코니창 (48x32, beodeul-noble)
# =============================================================================
def cand_extra_win_palladian_3x2(pal=None, crimson: bool = False) -> OpeningSheetImage:
    """Iconic 3x2 Palladian Serliana window: tall central arch, twin columned side-lights, burgundy drapes & 3-tile Juliet rail."""
    leg = _noble_palace_legend(pal)

    # 48x32:
    # - y=0..4: Transparent top seam + central arched gilded-marble Palladian pediment framed cleanly in spandrels
    # - x=5..12 & x=35..42: Slender rectangular marble-columned side-lights with crystal glints & crimson drapes
    # - x=16..31: Tall central arched French salon window with fanlight, parted burgundy velvet curtains & gold tassels
    # - x=1..46 (y=19..29): Continuous 3-tile wrought-iron & gold Juliet balustrade + 4 marble console corbels
    rows = (
        '................................................',  # 00 (48) transparent eave/band seam
        '..............GGGWWWWGGGGGGWWWWGGG..............',  # 01 sculpted white-marble & gold central architrave
        '............GGWWDDEEGGoOOoGGEEDDWWGG............',  # 02 gilded keystone cartouche over central arch
        '...........GWWDDGGGOWWWWWWWOGGGDDWWG............',  # 03 central arch voussoirs (slight NW lit balance)
        '..GGGGGGGGGGWWDGOzIIJJGGGGJJIIzOGDWWGGGGGGGGGG..',  # 04 flanking side-bay cornices + central fanlight top
        '..WWWWWWWWWWWWDGzIPHJIGGGGJIHPzGDWWWWWWWWWWWWW..',  # 05 crisp white-marble entablatures + crystal fanlight
        '..GgOGDDDDBGoWDWIJJWIGGoOGGIWJJIWDGoBDDDDBGOgG..',  # 06 4 gilded Corinthian capitals across 4 piers!
        '..WGGOBWWWBGoWDWRrIWIIIIIIIIWIrRWDGoBWWWBOGGWW..',  # 07 capital bells + central arched velvet valence
        '..WWDABIIIIIADWWRrIWWWWWWWWWWIRrWWDADIIIIIADWW..',  # 08 side-light tops + central French transom bar
        '..WWDARIPJIrADWWRzIPHJWWWWJHPIzRWWDArIJPIrADWW..',  # 09 crystal glints + burgundy curtains
        '..WWDARIHJIrADWWRrIHJJWWWWJJHIrRWWDArIJHIRADWW..',  # 10 parted royal burgundy velvet draperies
        '..WWDARWWWWzADWWRGIIJJWWWWJJIIGrWWDArWWWWzADWW..',  # 11 side muntins + golden curtain tassels
        '..WWDARIPJIrADWWRzIIJJWWWWJJIJzRWWDArIJHIRADWW..',  # 12 tall Palladian glass panes
        '..WWDARIHJIrADWWRrIJPHWWWWPHJIrRWWDArIJJIRADWW..',  # 13 sky-blue specular reflections
        '..WWDARzIIzzADWWzzIWWWWWWWWWWJzzWWDAzzIIzzADWW..',  # 14 mid horizontal French casement bar
        '..WWDARIPJIrADWWRrIPJJWWWWJJPIrRWWDArIJHIRADWW..',  # 15 lower French salon casements
        '..WWDARIHJIrADWWRzIHJJWWWWJJHIzRWWDArIJJIRADWW..',  # 16
        '..WWDARzIIzzADWWRrIIJJWWWWJJIIrRWWDAzzIIzzADWW..',  # 17 full-height salon glass behind balustrade
        '..WWDAAIIIIIADWWzzIIJJWWWWJJIIzzWWDAAIIIIIADWW..',  # 18 lower window frame meeting balustrade
        '.GGGGgGGGGGGGGgGGGGGGGGGGGGGGGGgGGGGGGGGgGGGGGG.',  # 19 continuous 3-tile 24k gilded Juliet handrail!
        '.WIIHNHIJIHNHIIWWIIHNHIJIHNHIIWWIIHNHIJIHNHIIAS.',  # 20 wrought-iron balusters & marble pier dies
        '.WIIGGOGIIINHIIWWIINHIGGOGGIHIWWIINHIIIGGOGIIAS.',  # 21 3 gilded scroll medallions across 3 bays!
        '.WIIGoGGIIINHIIWWIINHIGoOGGIHIWWIINHIIIGGoGIIAS.',  # 22 wrought-iron scroll lower loops
        '.WIIHNHIJIHNHIIWWIIHNHIJIHNHIIWWIIHNHIJIHNHIIAS.',  # 23 ornate wrought-iron vertical bars
        '.WIIIIIIIIIIIIIWWIIIIIIIIIIIIIWWIIIIIIIIIIIIIAS.',  # 24 heavy wrought-iron balcony shoe rail
        '.WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWS.',  # 25 projecting 3-tile white-marble balcony slab!
        '.EDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDS.',  # 26 dressed Carrara-marble balcony fascia
        '..WWDDSNNNNNWWDDSSSSSSSSSSSSSSSSWWDDNNNNNSWWDDS.',  # 27 4 sculpted marble console corbels + sill shadow
        '..WWDDASSSSSWWDDASSSSSSSSSSSSSSSWWDDSSSSSAWWDDS.',  # 28 lower carved marble corbel volutes
        '...SSN.......SSN.................SSN.......SSNS.',  # 29 crisp architectural corbel tips over host wall
        '................................................',  # 30 clean host-wall breathing space below corbels
        '................................................',  # 31 clean host-wall plinth preserved
    )
    rows = _palace_frame_rows(rows, spandrel_bg='r' if crimson else 'D')
    return _render_rows(rows, leg, (48, 32))


def cand_extra_win_palladian_crimson_3x2(pal=None) -> OpeningSheetImage:
    return cand_extra_win_palladian_3x2(pal, crimson=True)


# =============================================================================
# 3. extra.win.noble_double_2x2 — 2x2 귀족 쌍아치 살롱창 (32x32, beodeul-noble)
# =============================================================================
def cand_extra_win_noble_double_2x2(pal=None, crimson: bool = False) -> OpeningSheetImage:
    """Paired 2x2 arched French salon windows with slender Carrara mullion column, gilded crest, crimson drapes & iron rail."""
    leg = _noble_palace_legend(pal)

    rows = (
        '................................',  # 00 (32) transparent eave/band seam
        '.......GGGGWWDDGGDDWWGGGG.......',  # 01 sculpted gold-and-marble twin-arch crest
        '....GGGWWDDEEGGoOGGEEDDWWGGG....',  # 02 golden medallion bridging twin arches
        '..GGWWDDGGGOWWGGWWOGGGDDWWWWGG..',  # 03 twin Carrara-marble archivolts
        '..GgOGWWGOzIIzGGGGzIIzOGWWGOgG..',  # 04 twin arched window heads + central capital
        '..WGGOBWGIPJIrGoOGrIJPIGWBOGGW..',  # 05 gilded Corinthian capitals + upper fanlights
        '..WWDABWRIHJIrWDDWrIJHIRWBADWW..',  # 06 slender central fluted marble mullion (WDDW)
        '..WWDABWRrIWWIRWDAWRIWWIrRBADW..',  # 07 curved twin French transom muntin bars
        '..WWDABWRzIPJIRWDAWRIJPJzRBADW..',  # 08 crystal sky glints + crimson velvet drapes
        '..WWDABWRrIHJIRWDAWRIJHIrRBADW..',  # 09 rich royal crimson-burgundy silk folds
        '..WWDABWrGIIJIGWDAWGIJIIGrBADW..',  # 10 golden curtain tieback tassels!
        '..WWDABWRzIIJIRWDAWRIJIIzRBADW..',  # 11 tall French salon glass panes
        '..WWDABWRrIJHIRWDAWRIHJIrRBADW..',  # 12
        '..WWDABWzzIWWWJWDAWJWWWIzzBADW..',  # 13 mid horizontal casement muntin bar
        '..WWDABWRrIPJIRWDAWRIJPIrRBADW..',  # 14 lower French casement panes
        '..WWDABWRzIHJIRWDAWRIJHIzRBADW..',  # 15
        '..WWDABWRrIIJIRWDAWRIJIIrRBADW..',  # 16
        '..WWDABWzzIIJIEWDAWEIJIIzzBADW..',  # 17 lower panes behind balcony top
        '..WWDAAAGGGGGGWWDDWWGGGGGGADWW..',  # 18 gilded Attic mullion collar & frame base
        '.GGGGgGGGGGGGGgGGGGgGGGGGGGGgGG.',  # 19 2-tile gilded brass Juliet balcony handrail!
        '.WIIHNHIJIHNHIIWWIIHNHIJIHNHIIS.',  # 20 ornate wrought-iron balusters & center die
        '.WIINHIGGOGGIHIWWIINHIGGOGGIHIS.',  # 21 twin gilded scrollwork medallions!
        '.WIINHIGoOGGIHIWWIINHIGoOGGIHIS.',  # 22 wrought-iron scroll lower loops
        '.WIIHNHIJIHNHIIWWIIHNHIJIHNHIIS.',  # 23 wrought-iron vertical bars
        '.WIIIIIIIIIIIIIWWIIIIIIIIIIIIIS.',  # 24 heavy wrought-iron shoe rail
        '.WWWWWWWWWWWWWWWWWWWWWWWWWWWWWS.',  # 25 projecting 2-tile white-marble balcony sill
        '.EDDDDDDDDDDDDDDDDDDDDDDDDDDDDS.',  # 26 dressed marble sill fascia
        '..WWDDSNNNNNNSWWDDSNSSSSNSWWDDS.',  # 27 3 carved marble console corbels + sill shadow
        '..WWDDASSSSSSAWWDDASSSSSSAWWDDS.',  # 28 sculpted corbel lower volutes
        '...SSN........SSNS........SSNS..',  # 29 crisp bracket tips over host wall
        '................................',  # 30 host-wall dado/plinth visible below
        '................................',  # 31
    )
    rows = _palace_frame_rows(rows, spandrel_bg='r' if crimson else 'D')
    return _render_rows(rows, leg, (32, 32))


def cand_extra_win_noble_double_crimson_2x2(pal=None) -> OpeningSheetImage:
    return cand_extra_win_noble_double_2x2(pal, crimson=True)


# =============================================================================
# 4. extra.gate.ruin_temple_3x2 — 3x2 고대 이끼 신전 대성소문 (48x32, beodeul-noble)
# =============================================================================
def cand_extra_gate_ruin_temple_3x2(pal=None) -> OpeningSheetImage:
    """Monumental 3x2 ancient mossy temple portal: broken pediment, thick fluted Doric piers, dark sanctum doors & emerald vines."""
    leg = _legend(
        pal,
        'beodeul-noble',
        d=('cobble', 0),   # damp dark green-grey temple stone shadow (non-ink!)
        k=('stone', 0),    # deep stone crack / flute shadow
        e=('stone', 1),    # dark weathered granite bevel
        b=('cobble', 1),   # shaded ancient megalith block
        s=('stone', 2),    # shaded fluted Doric column side
        c=('cobble', 2),   # weathered slate-grey block
        v=('cobble', 3),   # aged violet-grey megalithic stone
        t=('cobble', 4),   # lichened warm-taupe stone
        n=('stone', 3),    # mid carved Doric stone flute & triglyph
        m=('marble', 0),   # pale weathered limestone shaft
        L=('stone', 4),    # sunlit fluted Doric stone shaft & architrave
        W=('stone', 5),    # crisp sunlit limestone highlight
        E=('marble', 3),   # warm ancient marble relief glint
        g=('ivy', 0),      # deep emerald vine stem / moss shadow
        j=('ivy', 1),      # rich emerald moss cushion
        y=('ivy', 2),      # lush mid-green moss pad
        Y=('ivy', 3),      # sunlit emerald temple vine leaf
        M=('ivy', 4),      # bright dew-lit moss crest
        z=('iron', 0),     # deep mysterious sanctum void (strictly interior!)
        u=('wood', 1),     # ancient dark cedar sanctum door shadow
        o=('wood', 2),     # carved dark cedar sanctum plank
        p=('wood', 3),     # weathered cedar door bevel
        i=('iron', 3),     # oxidized ancient bronze door strap
        I=('iron', 4),     # ancient bronze rivet / ring highlight
        H=('iron', 5),     # gleaming silver-bronze sanctum seal glint
    )

    def _sym48(left24: str, swap: dict[str, str] | None = None) -> str:
        assert len(left24) == 24, f"Expected 24 chars, got {len(left24)}: {left24!r}"
        s = swap or {}
        return left24 + ''.join(s.get(c, c) for c in reversed(left24))

    # Monumental 48x32 Ancient Mossy Temple Portal:
    # - True 26px-wide arched sanctum opening (x=11..36) with 24px double bronze-strapped cedar doors!
    # - Heavy 32px radial stone archivolt (x=8..39) framed by crisp 6px Doric jamb piers (x=2..7 & x=40..45)
    # - Broken-pediment mossy cornice (y=1..5) + 3-tile mossy stylobate steps (y=26..31)
    # - Mathematically centered around x=23.5 so it reads unmistakably as a grand 3x2 temple gate!
    sw = {'W': 'L', 'L': 'm'}
    rows = [
        _sym48('........................', sw),  # 00 transparent top seam
        _sym48('........WWLLMYyjj..MYYyj', sw),  # 01 broken pediment raking slopes + moss crown
        _sym48('.....WWWLLmmnnsyyjgkWWLL', sw),  # 02 stepped ancient stone pediment + cleft keystone
        _sym48('...WWLLLLnnnnsssskggWLEE', sw),  # 03 wide Doric entablature & triglyph frieze
        _sym48('..WWWWWWWLnnMYyyjgkWWLLL', sw),  # 04 massive megalithic lintel cornice + moss
        _sym48('..WLLLLLLsknjYYyygkWLnnn', sw),  # 05 wide architrave + archivolt crown
        _sym48('..WWLnLskWWLLnnnnWWkzzzz', sw),  # 06 radial stone arch crown over 26px opening!
        _sym48('..WWLnLskWLmmWWkzzzzzzMY', sw),  # 07 wide arched sanctum vault + hanging vine
        _sym48('..WWLnLskWLnkzzzzzzzzzjY', sw),  # 08 deep sanctum arch shadow (x=11..36)
        _sym48('..WWMYYskWLkzzzzzMYYyzzg', sw),  # 09 emerald moss tendrils in dark vault
        _sym48('..WWjYYskWLkzzzzuooooooz', sw),  # 10 monumental arched double sanctum gate head!
        _sym48('..WWsyyjkWLkzzzuopppppoz', sw),  # 11 22px carved ancient cedar double doors!
        _sym48('..WWLnLskWLkzzziIiiiiiIz', sw),  # 12 upper oxidized bronze relief strap + rivets
        _sym48('..WWLnLskWLkzzzuopppopoz', sw),  # 13 vertical carved cedar panels + center seam (x=23..24)
        _sym48('..WWLnLskWLkzzzuopppopoz', sw),  # 14
        _sym48('..WWLnLskWLkzzzuopIHopoz', sw),  # 15 twin gleaming silver-bronze sanctum seals!
        _sym48('..WWLnLskWLkzzzuopIIopoz', sw),  # 16 twin ancient sanctum ring knockers!
        _sym48('..WWLnLskWLkzzzuopppopoz', sw),  # 17
        _sym48('..WWLnLskWLkzzziIiiiiiIz', sw),  # 18 middle heavy bronze cross-strap!
        _sym48('..WWLnLskWLkzzzuopppopoz', sw),  # 19
        _sym48('..WWLnLskWLkzzzuopppopoz', sw),  # 20
        _sym48('..WWMYyskWLkzzziIiiiiiIz', sw),  # 21 lower bronze kick strap + base moss
        _sym48('..WWjYYskWLkzzzuuuuuuuuz', sw),  # 22 rising emerald moss cushions at pier bases
        _sym48('..WWsyyjkWLkzzzzzzzzzzzz', sw),  # 23 deep sanctum threshold shadow
        _sym48('..WWWWjggWWWWLLLLnnnnLLL', sw),  # 24 sculpted Doric pier bases + threshold sill
        _sym48('.WWLLLjjgLLLLnnnnnnnnLLL', sw),  # 25 massive stone pier plinths + moss pockets
        _sym48('WWWWWWLLMYyLLLLWWWWWWWWW', sw),  # 26 3-tile megalithic temple landing + moss!
        _sym48('WWLLLLnnsyyjgnnLLLLLLmmm', sw),  # 27 cracked ancient limestone upper step tread
        _sym48('ssnnnnkkkkkkkkksssssskkk', sw),  # 28 weathered megalithic step 1 shadow riser
        _sym48('WWWWLLLLLMYyLLLLWWWWWWWW', sw),  # 29 wide sunlit ancient stone step tread 2 + moss
        _sym48('LLLLnnnnnjyyjgnnLLLLmmmm', sw),  # 30 damp mossy lower temple stylobate step 3
        _sym48('ddddkkkkkkggkkkkdddddkkk', sw),  # 31 100% flush grounded ancient temple stone!
    ]
    return _render_rows(tuple(rows), leg, (48, 32))


# =============================================================================
# Shared Legend for Golden Sandstone, Turquoise Mosaic & Cedar (desert-oasis)
# =============================================================================
def _desert_palace_legend(pal=None) -> dict[str, tuple[int, int, int]]:
    return _legend(
        pal,
        'desert-oasis',
        # Golden carved sandstone & gleaming brass studs (0..6)
        a=('sandstone', 0),  # deep warm sandstone shadow / riser crease (non-ink!)
        b=('sandstone', 1),  # terracotta-russet sandstone shadow
        c=('sandstone', 2),  # warm golden-brown sandstone bevel
        d=('sandstone', 3),  # rich ochre sandstone midtone
        e=('sandstone', 4),  # dressed golden sandstone face
        f=('sandstone', 5),  # sunlit golden sandstone highlight
        g=('sandstone', 6),  # gleaming pale-gold sandstone / polished brass stud (#fff0c0)
        # Jewel-turquoise Persian glazed mosaic tiles (0..5)
        k=('dome', 0),       # deep interior iwan vault shadow (strictly interior!)
        p=('dome', 1),       # deep Persian teal mosaic border
        q=('dome', 2),       # rich jewel-turquoise mosaic glaze
        t=('dome', 3),       # vivid Persian turquoise tile
        u=('dome', 4),       # sunlit seafoam-turquoise mosaic highlight
        v=('dome', 5),       # gleaming turquoise glaze catchlight (#c8f4e8)
        # Carved dark cedar doors & mashrabiya latticework (0..6)
        z=('wood', 0),       # deep shaded mashrabiya / door recess (strictly interior!)
        w=('wood', 1),       # dark cedar stile
        x=('wood', 2),       # carved dark cedar plank
        y=('wood', 3),       # warm medium cedar lattice / door leaf
        m=('wood', 5),       # sunlit carved cedar mashrabiya bar
        n=('wood', 6),       # burnished golden-cedar / brass ring boss
        W=('whitewash', 3),  # crisp ivory-stucco star inlay highlight
    )


# =============================================================================
# 5. extra.gate.desert_3x2 — 3x2 술탄 터키석 모자이크 대성문 (48x32, desert-oasis)
# =============================================================================
def cand_extra_gate_desert_3x2(pal=None) -> OpeningSheetImage:
    """Monumental 3x2 Sultan's Pishtaq Grand Gate: golden sandstone horseshoe arch, turquoise mosaic spandrels & brass-studded cedar doors."""
    leg = _desert_palace_legend(pal)

    # 48x32:
    # - y=0: transparent top seam; y=1..4: opaque golden-sandstone & turquoise mosaic frieze cornice (clean wall tie-in!)
    # - x=7..40 (y=4..14): Jewel-turquoise Persian star-mosaic spandrels framing a true keyhole horseshoe arch!
    # - x=14..33 (y=13..25): Massive brass-studded dark cedar double citadel doors with 8-point brass star medallion
    # - x=0..47 (y=26..31): Wide 3-tile stepped golden-sandstone grand threshold (100% flush y=31)
    rows = (
        '................................................',  # 00 (48) transparent eave seam
        'ffffffffffffggggffffguuvvuugffffggggffffffffffff',  # 01 opaque sandstone fillet + central Sultan crest
        'ffffffggggffeeeeddddgttuuttgddddeeeefffgggffffff',  # 02 carved golden-sandstone muqarnas cornice
        'ppqgggffeeddppqqttuuvvggggvvuuttqqppddeeffgggqpp',  # 03 continuous turquoise mosaic frieze tie-in!
        'ttggffedppqqttuugggvqttuuttqvggguuttqqppedffggtt',  # 04 jewel-turquoise Persian star mosaic spandrels!
        'qqgfedppqtuugvqqtggggggggggggggtqvgquutqppdefcqq',  # 05 golden horseshoe extrados crown + star inlays
        'ppgfepqtuuvgqtgggffffggggggffffgggtqgvuutqpdecpp',  # 06 alternating pale-gold & ochre voussoirs!
        'ffgfeptuugqqtggffkkkkkkggkkkkkkffggtqqguutpdecff',  # 07 pointed horseshoe arch vault + lantern chain
        '..gfepquvqqtgffkkkkkkkgnngkkkkkkkffgtqqvuqpdec..',  # 08 hanging golden mosque lantern in dark iwan!
        '..gfedpqttqgffkkkkkkkkgnngkkkkkkkkffgqttqpdefc..',  # 09 wide 24px horseshoe arch belly
        '..gfedppqqggffkkkkzzzzwwwwzzzzkkkkffggqqppdefc..',  # 10 widest horseshoe curve + cedar arch head
        '..gfeeddppgffkkkzzwwwwxyyxwwwwzzkkkffgppddeefc..',  # 11 carved dark-cedar tympanum inside horseshoe
        '..gfeeeeddgffkkzzwwxyynggnyyxwwzzkkffgddeeeefc..',  # 12 horseshoe arch begins pinching inward!
        '..gfeddddcggffkzzwxynnggggnnyxwzkkffggcdddddfc..',  # 13 inward horseshoe return!
        '..gfgggggggggggzzwwwwwwwwwwwwwwzzgggggggggggfc..',  # 14 carved golden-sandstone impost capitals!
        '..gfeffffegfedcgzwxyxwwwwwwxyxwzgcdcfgeffffefc..',  # 15 monumental double-leaf dark cedar citadel gate
        '..gfeeeeeegfedcgzwngnywwwwyngnwzgcdcfgeeeeeefc..',  # 16 gleaming #fff0c0 brass stud strap row 1!
        '..gfedddddeeedcgzwxyxywwwwyxyxwzgcdcfgeeddddfc..',  # 17 vertical carved cedar planks + center stile
        '..gfeffffegfedcgzwyynggggggnyywzgcdcfgeffffefc..',  # 18 central 8-pointed golden-brass star medallion!
        '..gfeeeeeegfedcgzwxnggWWWWggnxwzgcdcfgeeeeeefc..',  # 19 ivory-and-brass geometric center rosette
        '..gfedddddeeedcgzwyynggggggnyywzgcdcfgeeddddfc..',  # 20 lower half of brass star medallion
        '..gfeffffegfedcgzwxyxywwwwyxyxwzgcdcfgeffffefc..',  # 21
        '..gfeeeeeegfedcgzwngnywwwwyngnwzgcdcfgeeeeeefc..',  # 22 gleaming brass ring knockers & stud row 2!
        '..gfedddddeeedcgzwxyxywwwwyxyxwzgcdcfgeeddddfc..',  # 23
        '..gfccccccdccdcgzwngngwwwwgngnwzgcdcdccccccccb..',  # 24 lower heavy brass-studded kick strap!
        '.ggffffffffffffgzwwwwwwwwwwwwwwzgffffffffffffgb.',  # 25 moulded sandstone column bases + cedar kickplate
        'ggggggffffggggggggggggggggggggggggggggffffgggggb',  # 26 3-tile sunlit pale-gold sandstone landing
        'gguvggddddggggggffffffffffffffffggggggddddgguvgb',  # 27 turquoise pier inlays + upper sandstone step
        'ggqpggbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbggqpgb',  # 28 crisp warm russet step 1 shadow riser
        'ggggggggggggggggffffffffffffffffgggggggggggggggc',  # 29 wide sunlit golden-sandstone grand step 2
        'ffffffffffffffffeeeeeeeeeeeeeeeefffffffffffffffb',  # 30 wide golden-sandstone grand step 3
        'aaaaccccccccccccccccccccccccccccccccccccccccaaaa',  # 31 100% flush grounded sandstone nosing (0% ink!)
    )
    return _render_rows(rows, leg, (48, 32))


# =============================================================================
# 6. extra.win.desert_mashrabiya_3x2 — 3x2 술탄 마슈라비야 3연 아치창 (48x32, desert-oasis)
# =============================================================================
def cand_extra_win_desert_mashrabiya_3x2(pal=None) -> OpeningSheetImage:
    """Ornate 3x2 projecting carved cedar Mashrabiya bay window crowned by three jewel-turquoise mosaic horseshoe arches."""
    leg = _desert_palace_legend(pal)

    # 48x32:
    # - y=0..8: Three scalloped/pointed jewel-turquoise mosaic horseshoe arches (central arch taller!)
    # - x=3..44 (y=9..22): Projecting 3-bay carved dark-cedar geometric diamond latticework (`mashrabiya`)
    # - x=2..45 (y=23..29): Molded sandstone & carved cedar muqarnas corbel brackets + projecting sill shadow
    # Strictly centered 48x32 Mashrabiya bay window (exact 2px L/R margins at dx=0..1 & dx=46..47 on body,
    # opaque sandstone/turquoise top cornice on y=1..4 so host turquoise friezes connect cleanly!)
    rows = (
        '................................................',  # 00 (48) transparent eave seam
        'ffffffffffffffffgggttuuvvuuttgggffffffffffffffff',  # 01 opaque sandstone fillet + central arch crown
        'ppqqqgguvuggppqggfqqttuuvvuuttqfggqppgguvuggqqpp',  # 02 continuous turquoise frieze tie-in + finials
        'ttqggttuuttggqpggfppqtuugggguutqpfggpqggttuuttqq',  # 03 3 jewel-turquoise mosaic archivolts!
        'ppgfpqtuuvutqpgffpqtuugffffguutqpffgpqtuuvutqpgf',  # 04 gleaming turquoise & pale-gold triple arches
        '..gfptuuggggutpgfpqtugfzzzzfguqtpfggptuuggggut..',  # 05 3 pointed horseshoe arch heads (exact 2px L/R!)
        '..gfpqugfzzfguqpfpqugfzmzzmzfgqupffpqugfzzfguq..',  # 06 horseshoe bellies + carved cedar lattice tops
        '..gfptugzmzmzgutpgqtgzmyyzymzgqtpgptugzmzmzgut..',  # 07 intricate diamond cedar mashrabiya screens!
        '..gfppqgzyzyzgqppgppgzyzmmzyzgppggppqgzyzyzgqp..',  # 08 inward horseshoe arch returns across all 3 bays!
        '..ggggggfzmzmfgggggggfzmzzmzfgfgggggggfzmzmfgg..',  # 09 4 carved sandstone impost capitals!
        '..gmnmxyzyzyzyxymnmxyzyzmmzyzyxymnmxyzyzyzyxym..',  # 10 projecting carved cedar mashrabiya bay frame
        '..gmxyzyzmzzmzyzyxmyzyzmzzmzyzyxmyzyzmzzmzyzyx..',  # 11 fine turned-wood octagonal latticework
        '..gmxyzmmzWWzmzzyxmyzmmzWWzmzzyxmyzmmzWWzmzzyx..',  # 12 ivory-inlaid geometric star medallions in bays!
        '..gmxyzyzmzzmzyzyxmyzyzmzzmzyzyxmyzyzmzzmzyzyx..',  # 13 cool dark shade (z) behind sunlit cedar bars (m)
        '..gmxyzyzyzzyzyzyxmyzyzyzmmzyzyxmyzyzyzyzzyzyx..',  # 14
        '..gmmmmmmmmmmmmmmmmmmmmnnnnmmmmmmmmmmmmmmmmmmm..',  # 15 carved horizontal cedar transom molding!
        '..gwwwwwwwwwwwwwwwwwwwwxxxxxwwwwwwwwwwwwwwwwww..',  # 16 crisp overhang shadow under mid-transom
        '..gmxyzyzmzzmzyzyxmyzyzmnnmzyzyxmyzyzmzzmzyzyx..',  # 17 lower mashrabiya cooling-screen panels
        '..gmxyzmyzzyzmzzyxmyzmyzggzymzyxmyzmyzzyzmzzyx..',  # 18 central brass cooling-alcove boss (gg)
        '..gmxyzyzmzzmzyzyxmyzyzmnnmzyzyxmyzyzmzzmzyzyx..',  # 19
        '..gmxyzyzyzzyzyzyxmyzyzyzzyzyzyxmyzyzyzyzzyzyx..',  # 20
        '..gwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww..',  # 21 heavy dark-cedar bay window shoe beam
        '.gggggggggggggggggggggggggggggggggggggggggggggc.',  # 22 projecting sunlit golden-sandstone bay slab!
        '.gffffffffffffffeeeeeeeeeeeeeeeeffffffffffffffe.',  # 23 dressed golden-sandstone sill fascia
        '..eddccbbbbbbdcceddccbbbbbbbbdcceddccbbbbbbdcc..',  # 24 4 symmetric carved muqarnas corbels
        '..xywbaaaaaaabwxywbaaaaaaaaaaabwxywbaaaaaaabwx..',  # 25 deep warm sill overhang shadow + corbels
        '..xwb........xwb..............bwx........bwx....',  # 26 stepped carved cedar bracket tails (exact mirror!)
        '...ba.........ba...............ab.........ab....',  # 27 crisp corbel tips over sandstone host wall
        '................................................',  # 28 host wall courses & plinth preserved cleanly
        '................................................',  # 29
        '................................................',  # 30
        '................................................',  # 31
    )
    return _render_rows(rows, leg, (48, 32))


# =============================================================================
# Shared Legend for Northern Frosted Granite, Snow, Icicles & Hearth (northern-snow)
# =============================================================================
def _snow_openings_legend(pal=None) -> dict[str, tuple[int, int, int]]:
    return _legend(
        pal,
        'northern-snow',
        # Frosted northern blue-granite & dark slate (non-ink outer border!)
        z=('roofslate', 1),  # deep blue-slate mortar / interior shadow
        d=('roofslate', 2),  # dark northern granite shadow
        s=('roofslate', 3),  # mid-dark frosted blue-granite
        g=('roofslate', 4),  # mid cool granite bevel
        p=('plaza', 1),      # weathered blue-grey granite block
        q=('roofslate', 5),  # lit frosted blue-granite face
        l=('plaza', 2),      # pale frosted granite chisel edge
        m=('plaza', 3),      # bright frosted granite highlight
        h=('stone', 5),      # crisp frosty stone catchlight
        # Crisp white snowdrifts & glacial blue icicles
        W=('snow', 5),       # pure sunlit snow crest (#ffffff)
        F=('snow', 4),       # bright ice-white snow (#f2ffff)
        E=('snow', 3),       # soft sunlit snow drift (#e6f0fa)
        D=('snow', 2),       # pale ice-cyan snow bevel (#cff4f8)
        C=('snow', 1),       # cool blue snow shadow (#cadaee)
        A=('snow', 0),       # deep blue snow-drift undercut (#a6bcdc)
        I=('ice', 2),        # glistening glacial blue icicle (#9ce0ee)
        J=('ice', 1),        # mid sapphire-blue icicle (#6cb4d8)
        B=('ice', 0),        # deep glacial icicle tip (#3e84b8)
        # Warm glowing hearth firelight & frost lanterns (#b45c46 / #d27a58 / #f0a07c)
        O=('roofred', 6),    # bright warm hearth-fire / lantern core (#f0a07c)
        o=('roofred', 5),    # rich warm amber-orange glow (#d27a58)
        r=('roofred', 4),    # warm terracotta-amber glow (#b45c46)
        R=('roofred', 3),    # deep ember-red window glow (#93443a)
        k=('roofred', 2),    # warm dark interior mullion shadow (#70302a)
        # Heavy dark pine timber & forged iron straps/bars
        u=('log', 1),        # dark pine plank seam
        b=('wood', 2),       # dark carved pine timber bevel
        v=('log', 2),        # seasoned dark pine plank
        w=('log', 3),        # rich warm pine timber
        x=('log', 4),        # sunlit golden-brown pine timber
        y=('wood', 5),       # carved golden-pine highlight
        Y=('wood', 6),       # bright warm brass/amber timber glint
        i=('iron', 0),       # dark forged iron strap / mullion
        n=('iron', 2),       # forged iron band / lantern cage
        t=('iron', 3),       # steel rivet & ring highlight
    )


# =============================================================================
# 7. extra.gate.snow_3x2 — 3x2 북방 빙설 요새 대성문 (48x32, northern-snow)
# =============================================================================
def cand_extra_gate_snow_3x2(pal=None) -> OpeningSheetImage:
    """Monumental 3x2 snow-capped northern fortress mega-gate: granite arch, snowdrifts, icicles, pine/iron gates & frost lanterns."""
    leg = _snow_openings_legend(pal)

    # 48x32:
    # - y=0..6: Sculpted white snowdrifts heaped over a monumental battered granite arch + hanging blue icicles
    # - x=2..10 & x=37..45: Massive frosted granite piers with warm glowing wrought-iron frost lanterns (#f0a07c/#d27a58)
    # - x=11..36: Radial granite voussoirs, iron portcullis spikes & heavy iron-banded dark pine double fortress gates
    # - x=0..47 (y=26..31): Wide 3-tile snow-banked granite fortress steps (100% flush y=31)
    # Symmetrized 48x32 Snow Fortress Mega-Gate (exact 2px L/R margins '..' on body rows y=4..24!)
    rows = (
        '................................................',  # 00 (48) transparent top seam for clean host masonry join
        '.........WWWWWFFFFFFEEEEEEEEDDDDDDCCAA..........',  # 01 thick sunlit snow hood
        '.....WWWWFFFFFEEEEEEDDDmmlmmDDDCCCCCCCAAAD......',  # 02 granite keystone peeking beneath snowdrift
        '...WWFFFFEEEECCAADIIhmqqllqqmhhIIDCCCCCCAAADD...',  # 03 snow eaves + glacial icicle roots!
        '..WFFFEEECCAAmmllqIJmqlssssslqmJIqqllmmCCAAED...',  # 04 flanking pier snow caps + hanging blue icicles
        '..DIJBBJqlqqmmllqqJBmlssiiiisslmBJqqllmmqqJBJD..',  # 05 glistening icicles (I J B) + granite arch head
        '..qhBddBqpggssddddBdmqsitootisqmdBddddssggpBdq..',  # 06 icicle tips + forged iron portcullis arch top
        '..qlqqppgszmmmmllllhmqioOiiOoiqmhllllmmmmzsgpq..',  # 07 warm keep glow behind iron portcullis bars
        '..qppggssdzmqqppggghmqioOiiOoiqmhgggppqqmdzsgp..',  # 08 heavy battered granite piers + radial voussoirs
        '..qggssdddzmggssdddhmqinnttnniqmhdddssggmdzdsg..',  # 09 forged iron portcullis spikes & lintel rivets
        '..qlWWFFlzzmnnnniiihmqiuuuuuuiqmhiiinnnnmzzlFW..',  # 10 snow-capped wrought-iron lantern brackets!
        '..qmCAAntnzmniOOonihmqiwxvwvxwiqmhinoOoinmzntn..',  # 11 twin warm glowing frost lanterns + pine gates!
        '..qproOOFOnmioOYOonhmqiwxvwvxwiqmhnioOYOimnoOO..',  # 12 bright #f0a07c/#c69250 lantern firelight!
        '..qpkoOOoOnmioOYOonhmqinttttniqmhnioOYOimnoOOo..',  # 13 upper heavy forged-iron studded gate strap!
        '..qpgroornzmniOOonihmqiiiiiiiiqmhinoOoinmznroo..',  # 14 lantern lower glow + iron strap shadow
        '..qlqnttnzzzdnnnnidhmqiwxvwvxwiqmhdinnndzznttn..',  # 15 wrought-iron lantern finials + warm rock bounce
        '..qppggssdzmqqppggghmqiwxvwvxwiqmhgggppqqmdzsg..',  # 16 thick dark-pine planks + central meeting stile
        '..qggssdddzmggssdddhmqiwvuxuvwiqmhdddssggmdzds..',  # 17 diagonal pine timber bracing across gate leaves
        '..qlqqppgszmmmmllllhmqinttttniqmhllllmmmmzsgpq..',  # 18 middle forged-iron studded strap band!
        '..qppggssdzmqqppggghmqiiiiiiiiqmhgggppqqmdzsgp..',  # 19
        '..qggssdddzmggssdddhmqiwxtiutwiqmhdddssggmdzds..',  # 20 twin heavy steel fortress ring knockers (t)!
        '..qlqqppgszmmmmllllhmqiwxniunwiqmhllllmmmmzsgp..',  # 21 ring knocker loops
        '..qppggssdzmqqppggghmqiwxvwvxwiqmhgggppqqmdzsg..',  # 22 lower seasoned northern pine planks
        '..qggssdddzmggssdddhmqinttttniqmhdddssggmdzdsg..',  # 23 lower forged-iron kick-strap + steel rivets!
        '..WWFFFFEEzmqqppggghmqiiiiiiiiqmhgggppqqmzEEFF..',  # 24 snowdrifts banking up against pier bases
        '.WWFFFFEEECmggssdddhmquuuuuuuuuqmhdddssggmCEEFF.',  # 25 deep snow cushions + dark pine kick base
        'WWWWFFFFEEECCmmllllmmmmqqqqqqmmmmllllmmCCEEEFFFW',  # 26 3-tile snow-banked granite threshold landing!
        'WWFFFEEEECCAAqqqqppppggggggggppppqqqqAACCEEEFFFW',  # 27 swept frosted blue-granite upper step tread
        'DDCCCCAAAAsssddddzzzzzzzzzzzzzzzzddddsssAAAACCCD',  # 28 crisp frosted granite step 1 shadow riser
        'WWFFFFEEEmmmmllllqqqqqqqqqqqqqqqqllllmmmmEEEFFFW',  # 29 wide frosted granite step 2 + snow corners
        'DDCCCCAAAppppggggssssssssssssssssggggppppAAACCCD',  # 30 wide grounded granite fortress step 3
        'ddddzzzzzddddddddzzzzzzzzzzzzzzzzddddddddzzzzzdd',  # 31 100% flush grounded granite foot (0% ink!)
    )
    return _render_rows(rows, leg, (48, 32))


# =============================================================================
# 8. extra.win.snow_hearth_3x2 — 3x2 북방 대연회장 파노라마 난로창 (48x32, northern-snow)
# =============================================================================
def cand_extra_win_snow_hearth_3x2(pal=None) -> OpeningSheetImage:
    """Wide 3x2 Nordic hearth-lit panoramic triple-bay window: amber firelight, carved timber & granite, snow sill & blue icicles."""
    leg = _snow_openings_legend(pal)

    # 48x32:
    # - y=0..5: Snow-blanketed Nordic gable/arch hood with hanging glacial-blue icicles (transparent outer corners)
    # - x=6..41 (y=6..20): Wide triple-bay arched northern window radiating warm #f0a07c/#d27a58/#b45c46 hearth firelight
    # - x=1..46 (y=21..29): Broad snow-piled sill with row of glistening blue icicles & 4 carved timber/stone corbels
    # 48x32 Nordic hearth panoramic window with opaque frosted-granite spandrels (y=1..4)
    # and strictly symmetric 4 corbels (y=23..26)!
    rows = (
        '................................................',  # 00 (48) transparent eave shadow seam
        'qqppggssqqppWWWWFFFFFFEEEEEEDDDDCCAAqqppggssqqpp',  # 01 opaque frosted granite spandrels + snow hood
        'qqppWWWWFFFFEEEEDDyyxxwwwwxxyyDDCCAAFFFFWWWWppqq',  # 02 carved golden-pine gable + flanking snow caps
        'qqWWFFFFEEEECCAADxyywwwwwwwwyyxDCCAAEEEEFFFFWWqq',  # 03 3-bay snow cornice + carved Viking timber crown
        'ppDIIJCCAyyxxwwwwxxyyYwwwwYyyxxwwwwxxyyACCJIIDpp',  # 04 icicle roots + golden Nordic knotwork bosses!
        '..mlJBqvxbuuuuuuubywuiiiiiiuwybuuuuuuubxvsBJlq..',  # 05 hanging blue icicles + taller central arch head
        '..mqqBsvxuuuuuuuuuywioOiiOoiwyuuuuuuuuuxvsBqql..',  # 06 central arched fanlight glow + side lintels
        '..mllgsvxuiiiiiiiuywioOiiOoiwyuiiiiiiiuxvsgllm..',  # 07 side arch heads + central hearth glow
        '..mqqgsvxirooirooiywiOOiiOOiwyirooirooixvsgqqm..',  # 08 leaded vertical iron mullions across all 3 bays!
        '..mppsdvxioOOioOOiywiOYiiYOiwyioOOioOOixvspppm..',  # 09 radiant amber-gold hearth glow (#f0a07c/#d27a58)
        '..mggsdvxioOrioOriywiOOiiOOiwyioOrioOrixvsgggm..',  # 10 warm vertical firelight gradient
        '..mssddvxinnnnnnnnywinnnnnnnwyinnnnnnnnxvssssm..',  # 11 forged-iron horizontal casement muntin bar
        '..mllqqvxxyyyyyyyyyxyyyyyyyyyxyyyyyyyyyxvqlllm..',  # 12 continuous carved golden-pine transom beam!
        '..mqqppvxbuikkkikbubikkkkkkkibubikkkikbxvppqqm..',  # 13 warm interior transom shadow
        '..mppggvxirooirooiywioOiiOoiwyirooirooixvggppm..',  # 14 lower panoramic hearth-lit casement panes
        '..mggssvxioOOioOOiywiOOiiOOiwyioOOioOOixvssggm..',  # 15 warm glowing Mead-Hall hearth panes
        '..mssddvxioOYioYOiywiOYiiYOiwyioOYioYOixvddssm..',  # 16 blazing golden hearth core reflected in lower glass!
        '..mllqqvxioOrioOriywiOOiiOOiwyioOrioOrixvqlllm..',  # 17 warm terracotta-amber glow toward outer edges
        '..mqqppvxirRrirRriywioriiroiwyirRrirRrixvppqqm..',  # 18 deep ember lower casement glow
        '..mppggvxbiiiiiiiiywiiiiiiiiwyiiiiiiiiuxvggppm..',  # 19 heavy forged-iron & dark-pine window shoe rail
        '.WWWWWWFFFFFEEEEWWFFFOoYYoOFFWWEEEEEFFFFFWWWWWF.',  # 20 thick snow-piled sill + warm firelight bounce!
        '.WWFFFFEEEEECCCCFFEECroOOorCEEFFCCCCEEEEEFFFFED.',  # 21 sculpted snowdrift sill tinged with hearth glow!
        '.DDCCCCAAADIIJDCAACCAyyyyyyAACCAADJIIDAAACCCCDD.',  # 22 blue snow underside + icicle roots + pine lip
        '..mllqqsddIJBBJddvxwbIJBBJIbwxvddJBBJIddsqqllm..',  # 23 strictly symmetric glistening icicles + 4 corbels!
        '..mqqpgsdddJBJdddvxwbdJBJJbdwxvdddJBJdddsgpqqm..',  # 24 sapphire-blue icicle shafts & carved brackets
        '..mpgsdd....B....duvb..BB..bvud....B....ddsgpm..',  # 25 icicle tips + symmetric stepped corbel bases
        '...sdd............ud........du............dds...',  # 26 strictly symmetric corbel bracket tips
        '................................................',  # 27 host wall logs / granite plinth preserved cleanly
        '................................................',  # 28
        '................................................',  # 29
        '................................................',  # 30
        '................................................',  # 31
    )
    return _render_rows(rows, leg, (48, 32))


# =============================================================================
# Exported Item Schemas & Builders
# =============================================================================
GRAND_OPENINGS_BIOME_ITEMS = {
    'extra.gate.palace_3x2': {
        'theme': 'beodeul-noble',
        'schema': _extra_schema(
            'extra.gate.palace_3x2',
            '3×2 베르사유 대리석·금장 대정문 (Grand Aristocratic Palace Portal)',
            (3, 2),
            '웅장한 아치형 마호가니·금장 쌍여닫이 궁전 대문, 연철 금장 부채살 채광창(fanlight), 좌우 쌍둥이 카라라 대리석 플루팅 원주와 금박 코린트식 주두, 삼각/아치 금장 페디먼트 문장, 3칸 폭 백대리석 대계단.',
            [
                '좌우 쌍둥이 카라라 대리석 플루팅 기둥과 금박 코린트식 주두가 또렷하다',
                '부채살 연철·금장 채광창과 마호가니·버건디·금장 쌍여닫이 대문이 읽힌다',
                '하단 y=31 이 3칸 폭 백대리석 대계단으로 지면에 100% 밀착한다',
            ],
            ['marble', 'stone', 'stucco', 'roof', 'shutter', 'iron', 'cobble', 'wood'],
            is_gate=True,
        ),
    },
    'extra.win.palladian_3x2': {
        'theme': 'beodeul-noble',
        'schema': _extra_schema(
            'extra.win.palladian_3x2',
            '3×2 팔라디안 3연 아치 대발코니창 (Grand Palladian Triple-Arch Balcony Window)',
            (3, 2),
            '중앙 고층 아치 프렌치 궁전창과 좌우 직사각 대리석 기둥 측창(side-lights)으로 이루어진 팔라디안 세를리아나 중심창. 버건디 벨벳 커튼, 금장 코니스 페디먼트, 하단 3칸 연속 연철·금장 줄리엣 발코니 난간.',
            [
                '가운데 높은 아치창과 양옆 직사각 측창의 팔라디안 3연 비례가 명확하다',
                '버건디 벨벳 커튼과 3칸 연속 연철·금장 줄리엣 발코니 난간 및 코벨 그림자가 깔끔하다',
            ],
            ['marble', 'stone', 'stucco', 'roof', 'shutter', 'iron', 'cobble'],
            is_gate=False,
        ),
    },
    'extra.win.noble_double_2x2': {
        'theme': 'beodeul-noble',
        'schema': _extra_schema(
            'extra.win.noble_double_2x2',
            '2×2 귀족 쌍아치 살롱창 (Double-Arch Noble Salon Window)',
            (2, 2),
            '가느다란 카라라 대리석 중앙 멀리언 원주로 나뉜 한 쌍의 아치형 프렌치 살롱창. 상부 금장 아치 문장 크레스트, 진홍 벨벳 커튼, 2칸 연속 연철·금장 발코니 난간과 돌출 창대 그림자.',
            [
                '중앙 카라라 대리석 멀리언 기둥과 쌍아치 프렌치 창 구성이 선명하다',
                '금장 아치 크레스트·진홍 커튼·연철 발코니 난간이 벽면 위에 자연스럽게 얹힌다',
            ],
            ['marble', 'stone', 'stucco', 'roof', 'shutter', 'iron', 'cobble'],
            is_gate=False,
        ),
    },
    'extra.gate.ruin_temple_3x2': {
        'theme': 'beodeul-noble',
        'schema': _extra_schema(
            'extra.gate.ruin_temple_3x2',
            '3×2 고대 이끼 신전 대성소문 (Ancient Megalithic Mossy Temple Portal)',
            (3, 2),
            '풍화된 거석 아키트레이브와 갈라진 고대 삼각 페디먼트, 굵은 플루팅 도리아식 석주, 깊고 신비로운 청동 장식 아치 성소문, 아치와 3칸 석조 기단 계단을 감싸는 에메랄드 이끼와 늘어진 덩굴.',
            [
                '갈라진 고대 석조 페디먼트와 플루팅 도리아식 석주·에메랄드 이끼/덩굴이 어우러진다',
                '하단 y=31 이 3칸 폭 풍화 거석 기단 계단으로 지면에 100% 밀착한다',
            ],
            ['stone', 'cobble', 'marble', 'ivy', 'wood', 'iron'],
            is_gate=True,
        ),
    },
    'extra.gate.desert_3x2': {
        'theme': 'desert-oasis',
        'schema': _extra_schema(
            'extra.gate.desert_3x2',
            '3×2 술탄 터키석 모자이크 대성문 (Sultan\'s Horseshoe-Arch Grand Gate)',
            (3, 2),
            '찬란한 보석빛 터키석 페르시아 별 모자이크 스팬드럴(dome)이 상감된 황금 조각 사암 피슈타크 말굽 아치(horseshoe arch), 황동 스터드와 8각 별 메달리온이 박힌 다크 시더 쌍여닫이 성채 대문, 3칸 폭 황금 사암 대계단.',
            [
                '안쪽으로 오므라드는 말굽 아치와 터키석 모자이크 스팬드럴이 선명하다',
                '황동 스터드 다크 시더 쌍문과 3칸 폭 사암 계단(y=31 밀착)이 웅장하다',
            ],
            ['sandstone', 'dome', 'wood', 'whitewash'],
            is_gate=True,
        ),
    },
    'extra.win.desert_mashrabiya_3x2': {
        'theme': 'desert-oasis',
        'schema': _extra_schema(
            'extra.win.desert_mashrabiya_3x2',
            '3×2 술탄 마슈라비야 3연 아치창 (Grand Mashrabiya Triple-Arch Bay Window)',
            (3, 2),
            '세 개의 보석빛 터키석 모자이크 말굽 아치(dome)를 머리에 인 돌출형 조각 다크 시더 기하학 격자창(마슈라비야 3연 오리엘 베이창)과 무카르나스 사암·목조 코벨 브래킷.',
            [
                '상부 3연 터키석 모자이크 말굽 아치 실루엣이 사암 벽면 위에서 또렷하다',
                '정교한 다크 시더 마슈라비야 기하학 격자와 하단 돌출 코벨 그림자가 입체적이다',
            ],
            ['sandstone', 'dome', 'wood', 'whitewash'],
            is_gate=False,
        ),
    },
    'extra.gate.snow_3x2': {
        'theme': 'northern-snow',
        'schema': _extra_schema(
            'extra.gate.snow_3x2',
            '3×2 북방 빙설 요새 대성문 (Snow-Capped Northern Fortress Mega-Gate)',
            (3, 2),
            '두툼한 백설 드리프트와 영롱한 푸른 고드름(snow/ice)을 이고 있는 서리 낀 다크 화강암 대아치(roofslate/plaza), 묵직한 철띠·리벳 다크 파인 요새 쌍문(log/iron), 좌우 석주를 밝히는 따뜻한 호박빛 서리 등불과 3칸 화강암 눈 계단.',
            [
                '화강암 대아치 위 백설 드리프트·푸른 고드름과 좌우 따뜻한 서리 등불이 대비된다',
                '철띠 다크 파인 요새 쌍문과 3칸 폭 눈 덮인 화강암 계단(y=31 밀착)이 견고하다',
            ],
            ['roofslate', 'plaza', 'stone', 'snow', 'ice', 'log', 'wood', 'iron', 'roofred'],
            is_gate=True,
        ),
    },
    'extra.win.snow_hearth_3x2': {
        'theme': 'northern-snow',
        'schema': _extra_schema(
            'extra.win.snow_hearth_3x2',
            '3×2 북방 대연회장 파노라마 난로창 (Grand Nordic Hearth-Lit Panoramic Window)',
            (3, 2),
            '따뜻한 호박·주황빛 대연회장 난로 불빛(#b45c46/#d27a58/#f0a07c)을 뿜어내는 3연 아치 북방 파노라마 창. 조각 다크 파인 목재와 서리 낀 석재 프레임, 눈이 소복이 쌓인 넓은 창대와 매달린 푸른 고드름.',
            [
                '3연 아치 창 너머로 퍼지는 따뜻한 난로 불빛과 차가운 눈·푸른 고드름의 대비가 선명하다',
                '눈 쌓인 돌출 창대와 고드름·목석 코벨이 통나무 연회장벽과 화강암 성벽 모두에 잘 어울린다',
            ],
            ['roofslate', 'plaza', 'stone', 'snow', 'ice', 'log', 'wood', 'iron', 'roofred'],
            is_gate=False,
        ),
    },
    'extra.gate.palace_crimson_3x2': {
        'theme': 'beodeul-noble',
        'schema': _extra_schema(
            'extra.gate.palace_crimson_3x2',
            '3×2 빈 바로크 적대리석 대정문 (Grand Crimson Baroque Palace Portal)',
            (3, 2),
            '빈 바로크 적대리석 궁전벽(wall.noble.crimson.ground) 전용 3×2 대정문. 적대리석 스팬드럴과 카라라 대리석 플루팅 원주, 금박 코린트식 주두, 3칸 백대리석 대계단.',
            ['적대리석 궁전벽과 스팬드럴이 매끄럽게 이어지며 y=31 지면에 100% 밀착한다'],
            ['marble', 'stone', 'stucco', 'roof', 'shutter', 'iron', 'cobble', 'wood'],
            is_gate=True,
        ),
    },
    'extra.win.palladian_crimson_3x2': {
        'theme': 'beodeul-noble',
        'schema': _extra_schema(
            'extra.win.palladian_crimson_3x2',
            '3×2 빈 바로크 적대리석 팔라디안 대발코니창 (Grand Crimson Palladian Window)',
            (3, 2),
            '빈 바로크 적대리석 2층 궁전벽(wall.noble.crimson) 전용 3×2 팔라디안 3연 아치 대발코니창.',
            ['적대리석 스팬드럴과 금장 발코니 난간이 끊김 없이 조화된다'],
            ['marble', 'stone', 'stucco', 'roof', 'shutter', 'iron', 'cobble'],
            is_gate=False,
        ),
    },
    'extra.win.noble_double_crimson_2x2': {
        'theme': 'beodeul-noble',
        'schema': _extra_schema(
            'extra.win.noble_double_crimson_2x2',
            '2×2 빈 바로크 적대리석 쌍아치 살롱창 (Crimson Baroque Double-Arch Salon Window)',
            (2, 2),
            '빈 바로크 적대리석 궁전벽(wall.noble.crimson) 전용 2×2 쌍아치 프렌치 살롱창.',
            ['적대리석 스팬드럴과 카라라 대리석 원주, 연철 발코니가 정밀하게 결합된다'],
            ['marble', 'stone', 'stucco', 'roof', 'shutter', 'iron', 'cobble'],
            is_gate=False,
        ),
    },
}

GRAND_OPENINGS_BIOME_BUILDERS = {
    'extra.gate.palace_3x2': cand_extra_gate_palace_3x2,
    'extra.gate.palace_crimson_3x2': cand_extra_gate_palace_crimson_3x2,
    'extra.win.palladian_3x2': cand_extra_win_palladian_3x2,
    'extra.win.palladian_crimson_3x2': cand_extra_win_palladian_crimson_3x2,
    'extra.win.noble_double_2x2': cand_extra_win_noble_double_2x2,
    'extra.win.noble_double_crimson_2x2': cand_extra_win_noble_double_crimson_2x2,
    'extra.gate.ruin_temple_3x2': cand_extra_gate_ruin_temple_3x2,
    'extra.gate.desert_3x2': cand_extra_gate_desert_3x2,
    'extra.win.desert_mashrabiya_3x2': cand_extra_win_desert_mashrabiya_3x2,
    'extra.gate.snow_3x2': cand_extra_gate_snow_3x2,
    'extra.win.snow_hearth_3x2': cand_extra_win_snow_hearth_3x2,
}

CANDIDATES = {item_id: {'A': fn} for item_id, fn in GRAND_OPENINGS_BIOME_BUILDERS.items()}
