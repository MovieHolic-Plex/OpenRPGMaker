"""Standalone aristocratic palace / chateau & ancient mossy sanctum parts for building-kit (beodeul-noble).

Authors 6 modular sets strictly locked to `harness-data/building-kit/beodeul-noble/palette.json`
(50 colors, ZERO #000000, 100% binary alpha):
  1. wall.noble.marble        -> cand_wall_noble_marble(pal)        [80x32, 2F calm Carrara marble + Juliet balcony]
  2. wall.noble.marble.ground -> cand_wall_noble_marble_ground(pal) [80x32, 1F flush French salon window + grand portal]
  3. wall.noble.rustic        -> cand_wall_noble_rustic(pal)        [80x32, 1F rusticated limestone base]
  4. band.noble.balustrade    -> cand_band_noble_balustrade(pal)    [48x16, gilded marble balustrade cornice]
  5. roof.noble.mansard_iron  -> cand_roof_noble_mansard_iron(pal)  [80x48, straight 45 deg Parisian mansard + uniform lucarnes]
  6. roof.ruin.mossy_hip      -> cand_roof_ruin_mossy_hip(pal)      [80x48, weathered mossy ancient temple slate roof]
"""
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

THEME = 'beodeul-noble'
ROUND = 'wall-styles-v2-noble'
WAVE = 'style'
NOTES = {}


class NobleSheetImage(Image.Image):
    """PIL.Image subclass that also supports .img(), .pil(), .a, and (cv, meta) tuple unpacking."""

    def __init__(self, pil_im, meta=None):
        self.__dict__.update(pil_im.__dict__)
        self._meta = {} if meta is None else dict(meta)

    def img(self):
        return Image.fromarray(np.array(self.convert('RGBA')), 'RGBA')

    def pil(self):
        return self.img()

    @property
    def a(self):
        return np.array(self.convert('RGBA'))

    def __iter__(self):
        yield self
        yield self._meta


def _pal_legend(pal, **mapping):
    p = pal if isinstance(pal, dict) and 'ramps' in pal else dot.palette(THEME)
    ramps = p['ramps']
    out = {}
    for ch, (ramp_name, idx) in mapping.items():
        r = ramps[ramp_name]
        c = r[idx if idx >= 0 else len(r) + idx]
        out[ch] = dot.hx(c)
    return out


def _render_rows(rows, leg, expected_size):
    cv = dot.grid(rows, leg, w=expected_size[0], h=expected_size[1])
    return NobleSheetImage(cv.img(), {})


def _wall_schema(item_id, title, brief, accept, extra_ramps):
    return {
        'id': item_id,
        'wave': 'wall',
        'kind': 'set',
        'title': title,
        'size': [5, 2],
        'layer': 'lower',
        'walk': 'X 막힘 · 문 칸만 o',
        'brief': brief,
        'accept': list(accept),
        'extraRamps': list(extra_ramps),
        'pieces': [
            {'id': 'l', 'role': 'l', 'title': '왼끝', 'at': [0, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'm', 'role': 'm', 'title': '가운데(반복)', 'at': [1, 0], 'size': [1, 2], 'kind': 'wall', 'tileable': 'x'},
            {'id': 'w', 'role': 'w', 'title': '창 칸', 'at': [2, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'd', 'role': 'd', 'title': '문 칸', 'at': [3, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'r', 'role': 'r', 'title': '오른끝', 'at': [4, 0], 'size': [1, 2], 'kind': 'wall'},
        ],
        'joins': [
            ['l', 'm', 'x'],
            ['m', 'm', 'x'],
            ['m', 'w', 'x'],
            ['w', 'm', 'x'],
            ['m', 'd', 'x'],
            ['d', 'm', 'x'],
            ['w', 'd', 'x'],
            ['d', 'w', 'x'],
            ['l', 'w', 'x'],
            ['w', 'r', 'x'],
            ['m', 'r', 'x'],
            ['l', 'd', 'x'],
            ['d', 'r', 'x'],
        ],
    }


def _marble_common(pal=None):
    """Shared Carrara marble legend + calm aristocratic l, m, d, r bays for 2F and 1F marble walls."""
    leg = _pal_legend(
        pal,
        # Bright dressed ivory-white Carrara marble + soft silver/warm bevels
        W=('marble', 5),  # #f7fdff gleaming white Carrara marble
        D=('stone', 5),   # #dee0dd crisp cool-white marble face
        E=('marble', 3),  # #ecd6c6 sunlit warm ivory marble
        M=('marble', 2),  # #c4c6c3 soft silver-grey Carrara marble vein / niche bevel
        C=('stucco', 2),  # #c8b5a8 warm travertine subtle recess
        B=('marble', 1),  # #bcaaa0 subtle warm marble bevel crease
        A=('marble', 0),  # #9d9f9c classical marble flute & molding shadow
        # 4-tone gilded gold trim (capitals, arch pediments, 2px niche clasp, door coffers)
        G=('marble', 4),  # #f7e59c bright gilt gold leaf
        g=('roof', 5),    # #f0df97 pale champagne gold
        O=('roof', 3),    # #c97a33 burnished bronze-gold
        o=('roof', 2),    # #9b5d2b antique gold shadow
        # Stone plinth & architectural shadow (non-ink on outer border!)
        S=('stone', 3),   # #929491 medium stone shadow
        N=('stone', 2),   # #5a5b62 deep cornice/balcony shadow
        K=('stone', 0),   # #37383c crisp dark stone shadow
        # Wrought-iron Juliet balcony & palace glass (interior x=2..13, y=5..25 only)
        I=('iron', 0),    # #14121f midnight palace glass & wrought-iron scroll
        J=('iron', 3),    # #646874 steel-blue glass reflection
        H=('iron', 4),    # #848a92 sky-blue specular glint / iron highlight
        P=('iron', 5),    # #a8aeb0 bright crystal glass sparkle
        # Royal burgundy velvet drapery & grand carved mahogany doors
        R=('shutter', 4),  # #8d3938 crimson-burgundy silk curtain fold
        r=('shutter', 3),  # #863736 royal velvet burgundy drapery / lacquer
        z=('roof', 0),     # #582840 deep plum-velvet curtain shadow
        m=('shutter', 2),  # #633712 polished mahogany
        v=('shutter', 1),  # #452a17 dark carved mahogany stile
        u=('shutter', 0),  # #312210 deep espresso mahogany shadow
    )

    # Calm recessed Carrara marble rectangular corner paneling on l (ZERO yellow bullseye rosette!)
    l_rows = (
        'SNNNSNNNNNSNNNNN',  # 00 roof-eave soffit cast shadow
        'AGGGOGgGGgOGGGGO',  # 01 gilded egg-and-dart upper entablature frieze
        'AGGGGWWWWWWDDGGG',  # 02 white-marble architrave + gilded Corinthian abacus
        'AGgOGADDDDDDDOgG',  # 03 gilded Corinthian volutes
        'AOgGoBWWWWWWWoGG',  # 04 gilded acanthus capital leaves
        'AGOGoBDDDDDDDOGO',  # 05 lower capital bell
        'AWGWABWWWWWWWWGG',  # 06 gilded astragal collar + sunlit marble shaft start
        'AWDWABDDDDDDWAWW',  # 07 outer corner fluted pilaster (x=0..4) + inter-bay flute (x=13..15)
        'AWDWABBBBBBBMAWW',  # 08 subtle #bcaaa0/#c4c6c3 recessed Carrara panel top bevel
        'AWDWABWWWWWWDAWW',  # 09 crisp #f7fdff inner marble frame highlight
        'AWDWABWDDDDEWAWW',  # 10 calm luminous Carrara marble field
        'AWDWABWDDMEEWAWW',  # 11 delicate diagonal Carrara vein (#c4c6c3 / #ecd6c6)
        'AWDWABWDMMEDWAWW',  # 12
        'AWDWABWMMEEDWAWW',  # 13
        'AWDWABWEEEEDWAWW',  # 14 serene ivory-white Carrara breathing space
        'AWDWABWDDDDEWAWW',  # 15
        'AWDWABWDDDEEWAWW',  # 16
        'AWDWABWDDEEMWAWW',  # 17 lower soft Carrara vein
        'AWDWABWDEEMMWAWW',  # 18
        'AWDWABWEEEMDWAWW',  # 19
        'AWDWABWDDDDDWAWW',  # 20
        'AWDWABWWWWWWWAWW',  # 21 recessed panel sunlit bottom bevel
        'AWDWABBBBBBBDAWW',  # 22 subtle #bcaaa0 panel bottom crease
        'AWWWABWWWWWWWWAW',  # 23 classical marble dado torus highlight
        'ABBBABAAAAAAABAA',  # 24 dado shadow necking
        'AWDWABDDDDDDDAWW',  # 25 lower wainscot marble
        'AWWWWAWWWWWWWWWW',  # 26 stepped Attic pilaster base upper torus
        'AGOGOBBBBBBBBGOG',  # 27 gilded bronze pilaster base fillet
        'SWWWWDWWWWWWWWWW',  # 28 projecting white-marble plinth cap
        'SDDDDEDDDDDDDDDD',  # 29 dressed pale-marble base block
        'SAAAASAAAAAAAAAA',  # 30 base chamfer shadow (col 15 'A' meets m_rows[30] col 0 'S' cleanly)
        'KNNNNSNNNNNNNNNN',  # 31 solid stone ground contact
    )

    # Refined low-contrast carved ivory-marble classical niche on m with ONLY a delicate 2px gilt accent (GG at y=12)
    m_rows = (
        'NNNNNSNNNNNSNNNN',  # 00 col 0 == col 15 on every row (S seam = 0.0!)
        'OGgGGgOGgGGgOGGO',  # 01 continuous gilded upper frieze
        'GGWWWWWWWWWWDDGG',  # 02 white-marble architrave + gilded pilaster abacus
        'GgADDDDDDDDDDOgG',  # 03 gilded Corinthian capitals on bay pilasters
        'GGADWWWWWWWWWoGG',  # 04
        'OOBDDDDDDDDDDOGO',  # 05
        'GGBWWWWWWWWWWWGG',  # 06 gilded astragal necking
        'WADDDDDDDDDDDAWW',  # 07 fluted marble pilasters at x=0..1 & x=13..15
        'WADBBBBBBBBMDAWW',  # 08 calm recessed marble panel top bevel
        'WADBAWWWWWWWDAWW',  # 09 crisp white-marble inner frame
        'WADBAWDDDDDDWAWW',  # 10 luminous Carrara marble margin
        'WADBAWDMBBMDWAWW',  # 11 low-contrast sculpted marble classical niche arch
        'WADBAWBMGGMBWAWW',  # 12 delicate 2px gilt keystone clasp (#f7e59c) at crown of ivory niche!
        'WADBAWBWWWWBWAWW',  # 13 sunlit carved white-marble niche soffit
        'WADBAWBWEEEWMAWW',  # 14 serene carved warm-ivory (#ecd6c6) classical niche recess
        'WADBAWBWEEEWMAWW',  # 15
        'WADBAWBWEEMWMAWW',  # 16 soft ivory-and-silver marble shading inside niche
        'WADBAWBWMMMWMAWW',  # 17 carved marble niche apse base
        'WADBAWWWWWWWWAWW',  # 18 crisp white-marble niche sill
        'WADBAWDMBBMDWAWW',  # 19 subtle carved marble sill console bevel
        'WADBAWDDDDDEWAWW',  # 20 calm Carrara marble lower field
        'WADBAWWWWWWWWAWW',  # 21 sunlit lower panel molding
        'WADBBBBBBBBBDAWW',  # 22 panel underside crease
        'WAWWWWWWWWWWWWAW',  # 23 classical marble dado rail
        'AAAAAAAAAAAAAABA',  # 24 dado necking
        'WADDDDDDDDDDDAWW',  # 25 lower marble wainscot
        'WWWWWWWWWWWWWWWW',  # 26 stepped marble pilaster base torus
        'GOBBBBBBBBBBBBOG',  # 27 gilded bronze base ring
        'WWWWWWWWWWWWWWWW',  # 28 projecting white-marble plinth cap
        'DDDDEDDDDDDDDDDD',  # 29 dressed marble base course
        'SAAASAAAAAAAAAAS',  # 30
        'NNNNSNNNNNNNNNNN',  # 31
    )

    # Grand gilded-arch mahogany double-leaf palace entrance with white marble entry steps
    d_rows = (
        'NNNNNSNNNNNSNNNN',  # 00
        'OGgGGgOGgGGgOGGO',  # 01
        'GGWWWWGGGGWWWWGG',  # 02 monumental portal keystone crest
        'GgADGGGGGGGGDOgG',  # 03 grand gilded-arch portal pediment
        'GGGOWWWWWWGODoGG',  # 04 white-marble & gold archivolt
        'OOBWOzIGGIzOWOGO',  # 05 arched sunburst fanlight top
        'GGBWIJGooGJIWWGG',  # 06 gilded radiating fanlight spokes over dark glass
        'WADWIHGIIGHIWAWW',  # 07 crystal fanlight glint + gold center rays
        'WADWIIIGGIIIWAWW',  # 08 fanlight base
        'WADWGGGGGGGGWAWW',  # 09 gilded bronze portal transom lintel
        'WADWooooooooWAWW',  # 10 carved lintel shadow
        'WADWuvvvvvvuWAWW',  # 11 grand mahogany double-leaf palace door head
        'WADWvmGGGGmvWAWW',  # 12 upper gilded brass/gold coffered door panels
        'WADWvGrrRRGvWAWW',  # 13 royal burgundy lacquer inside gold door frames
        'WADWvGrGOGGvWAWW',  # 14 sculpted gold floral bosses inside upper panels
        'WADWvGrrRRGvWAWW',  # 15
        'WADWvmGGGGmvWAWW',  # 16 upper gilded panel bottom rail
        'WADWuvvvvvvuWAWW',  # 17 heavy carved mahogany lock rail
        'WADWvmrGGrmvWAWW',  # 18 gleaming golden palace door handles (G)
        'WADWvmrOOrmvWAWW',  # 19 handle escutcheon plates
        'WADWvmGGGGmvWAWW',  # 20 lower gilded brass/gold coffered door panels
        'WADWvGrrRRGvWAWW',  # 21
        'WADWvGrOOrrvWAWW',  # 22
        'WADWvGrrRRGvWAWW',  # 23
        'WADWvmGGGGmvWAWW',  # 24 lower gilded panel bottom
        'WADWuuuuuuuuWAWW',  # 25 espresso mahogany kick plate
        'WWWWWWWWWWWWWWWW',  # 26 top white-marble palace threshold landing
        'WWDDDDDDDDDDDDWW',  # 27 marble cheek blocks + upper step edge
        'WWBAAAAAAAAAAAWW',  # 28 step 1 shadow riser flanked by marble balustrades
        'WWWWWWWWWWWWWWWW',  # 29 wide stepped white-marble entrance stair tread 2
        'SWWWWWWWWWWWWWWS',  # 30 wide stepped white-marble entrance stair tread 3
        'NSSSSSSSSSSSSSSN',  # 31 grounded marble stair nosing
    )

    # Calm recessed Carrara marble rectangular corner paneling on r (ZERO yellow bullseye rosette!)
    r_rows = (
        'NNNNNSNNNNNSNNNS',  # 00
        'OGgGGgOGGGGOggOA',  # 01
        'GGWWWWWWDDGGGGAS',  # 02 gilded Corinthian abacus on right corner pilaster
        'GgADDDDDDDOgOgAS',  # 03
        'GGADWWWWWWGgGoOS',  # 04
        'OOBDDDDDDDOGOGOS',  # 05
        'GGBWWWWWWWWGWDWS',  # 06
        'WADDDDDDDDDBWDAS',  # 07 right corner fluted marble pilaster (W D A S)
        'WADBBBBBBBBMWDAS',  # 08 subtle #bcaaa0/#c4c6c3 recessed Carrara panel top bevel
        'WADBAWWWWWWBWDAS',  # 09 crisp #f7fdff inner frame highlight
        'WADBAWDDDDEBWDAS',  # 10 calm luminous Carrara marble field
        'WADBAWDDMEEBWDAS',  # 11 delicate diagonal Carrara vein (#c4c6c3 / #ecd6c6)
        'WADBAWDMMEDBWDAS',  # 12
        'WADBAWMMEEDBWDAS',  # 13
        'WADBAWEEEEDBWDAS',  # 14 serene ivory-white Carrara breathing space
        'WADBAWDDDDEBWDAS',  # 15
        'WADBAWDDDEEBWDAS',  # 16
        'WADBAWDDEEMBWDAS',  # 17
        'WADBAWDEEMMBWDAS',  # 18
        'WADBAWEEEMDBWDAS',  # 19
        'WADBAWDDDDDBWDAS',  # 20
        'WADBAWWWWWWBWDAS',  # 21 sunlit bottom inner bevel
        'WADBBBBBBBBBWDAS',  # 22 subtle #bcaaa0 bottom crease
        'WAWWWWWWWWWWWDBS',  # 23
        'AAAAAAAAAAAAABAS',  # 24
        'WADDDDDDDDDBWDAS',  # 25
        'WWWWWWWWWWWWWWAS',  # 26
        'GOBBBBBBBBBBGOGS',  # 27
        'WWWWWWWWWWWWDWDS',  # 28
        'DDDDEDDDDDDDDDSS',  # 29
        'SAAASAAAAAAAAASS',  # 30
        'NNNNSNNNNNNNNNSK',  # 31
    )

    return leg, l_rows, m_rows, d_rows, r_rows


# =============================================================================
# 1. wall.noble.marble — 귀족 대리석 궁전벽 2층용 (Calm Carrara Marble + Juliet Balcony)
# =============================================================================
def cand_wall_noble_marble(pal=None):
    leg, l_rows, m_rows, d_rows, r_rows = _marble_common(pal)

    # Tall arched burgundy-draped French window + wrought-iron Juliet balcony + gilded capitals
    w_rows = (
        'NNNNNSNNNNNSNNNN',  # 00
        'OGgGGgOGgGGgOGGO',  # 01
        'GGWWWWWGGWWWWWGG',  # 02 gilded keystone crest meets architrave
        'GgADDGGGGGGDDOgG',  # 03 gilded gold arch pediment crown (#f7e59c / #c97a33)
        'GGDGOWWWWOGDDoGG',  # 04 sculpted gold pediment + white-marble archivolt
        'OOBGOzIIIIzOGOGO',  # 05 arched palace window head + deep midnight glass
        'GGBWOzPHJIzOWWGG',  # 06 crystal sky reflection + gilded arch trim
        'WADWAIHJWJIIWAWW',  # 07 arched French window upper glass + white mullion
        'WADWRrIJWJIrrAWW',  # 08 royal burgundy velvet curtains (#8d3938 / #863736) at jambs
        'WADWRrIWWWIRrAWW',  # 09 curved French transom bar
        'WADWRzIPWJIRzAWW',  # 10 crystal sparkle P/H + velvet drapery folds
        'WADWRrIHWJIRrAWW',  # 11
        'WADWrGIIWJIGrAWW',  # 12 golden curtain tieback tassels (G)
        'WADWRzIIWJIRzAWW',  # 13
        'WADWRrIJHJIRrAWW',  # 14
        'WADWzzIWWWJzzAWW',  # 15 mid casement rail
        'WADWRrIPJIIrrAWW',  # 16 tall French casement lower panes
        'WADWRzIHJIIrzAWW',  # 17
        'WADWzzIIWJIzzAWW',  # 18 behind balcony top
        'WAGGgGGGGGGgGAWW',  # 19 ornate Juliet balcony gilded brass handrail (#f7e59c)!
        'WAINHIHNJNHINAWW',  # 20 wrought-iron Juliet balcony balusters & scrollwork
        'WAINIIGGOGGIIAWW',  # 21 gilded central medallion scroll on iron railing!
        'WAINHINGoGNIIAWW',  # 22 wrought-iron scroll lower loop
        'WAINHIHNJNHINAWW',  # 23 wrought-iron vertical bars
        'WAKIIIIIIIIIIAWW',  # 24 heavy wrought-iron balcony shoe rail
        'WAWWWWWWWWWWWWAW',  # 25 projecting white-marble Juliet balcony slab
        'WWADWDDDDDDWDWWW',  # 26 twin carved marble balcony corbel brackets
        'GOBNSNNNNNNSNBOG',  # 27 deep shadow beneath balcony corbels + gilt base
        'WWWWWWWWWWWWWWWW',  # 28 white-marble plinth cap
        'DDDDEDDDDDDDDDDD',  # 29
        'SAAASAAAAAAAAAAS',  # 30
        'NNNNSNNNNNNNNNNN',  # 31
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# =============================================================================
# 2. wall.noble.marble.ground — 귀족 대리석 궁전벽 1층용 (Flush Salon Window + Grand Portal)
# =============================================================================
def cand_wall_noble_marble_ground(pal=None):
    leg, l_rows, m_rows, d_rows, r_rows = _marble_common(pal)

    # Ground-floor tall arched French salon window seated FLUSH on dressed stone plinth sill
    # (ZERO cantilevered 2nd-story corbel Juliet balcony brackets hovering above grass!)
    w_rows = (
        'NNNNNSNNNNNSNNNN',  # 00
        'OGgGGgOGgGGgOGGO',  # 01
        'GGWWWWWGGWWWWWGG',  # 02 gilded keystone crest meets architrave
        'GgADDGGGGGGDDOgG',  # 03 gilded gold arch pediment crown (#f7e59c / #c97a33)
        'GGDGOWWWWOGDDoGG',  # 04 sculpted gold pediment + white-marble archivolt
        'OOBGOzIIIIzOGOGO',  # 05 arched salon window head + deep midnight glass
        'GGBWOzPHJIzOWWGG',  # 06 crystal sky reflection + gilded arch trim
        'WADWAIHJWJIIWAWW',  # 07 arched French salon upper glass + white mullion
        'WADWRrIJWJIrrAWW',  # 08 royal burgundy velvet curtains (#8d3938 / #863736) at jambs
        'WADWRrIWWWIRrAWW',  # 09 upper French transom bar
        'WADWRzIPWJIRzAWW',  # 10 crystal sparkle P/H + velvet drapery folds
        'WADWRrIHWJIRrAWW',  # 11
        'WADWrGIIWJIGrAWW',  # 12 golden curtain tieback tassels (G)
        'WADWRzIIWJIRzAWW',  # 13
        'WADWRrIJHJIRrAWW',  # 14
        'WADWzzIWWWJzzAWW',  # 15 mid French casement rail
        'WADWRrIPJWIrrAWW',  # 16 tall ground-floor salon casement panes
        'WADWRzIHJWIrzAWW',  # 17
        'WADWRrIIWJIRrAWW',  # 18 full-height salon drapery & central white-marble mullion
        'WADWzzIWWWJzzAWW',  # 19 lower French casement muntin bar
        'WADWRrIHJWIRrAWW',  # 20 lower crystal-lit salon glass panes
        'WADWRzIJWJIRzAWW',  # 21 velvet curtain lower hems
        'WADWzzIIWJIzzAWW',  # 22 deep salon casement base glass
        'WAWWAAIIIIIIAAWW',  # 23 molded marble window shoe frame aligned with dado torus
        'AWWWWWWWWWWWWWWA',  # 24 projecting dressed white-marble salon sill top (seated flush!)
        'WADBBBBMMMMBBDAW',  # 25 dressed marble sill apron seated directly onto plinth torus
        'WWWWWWWWWWWWWWWW',  # 26 continuous dressed marble plinth upper torus (ZERO corbel brackets!)
        'GOBBBBBBBBBBBBOG',  # 27 continuous gilded bronze pilaster base ring + flush plinth fillet
        'WWWWWWWWWWWWWWWW',  # 28 projecting dressed white-marble plinth cap
        'DDDDEDDDDDDDDDDD',  # 29 dressed pale-stone plinth course
        'SAAASAAAAAAAAAAS',  # 30 plinth chamfer shadow
        'NNNNSNNNNNNNNNNN',  # 31 solid grounded stone foot
    )
    # Keep col 0..2 / col 13..15 aligned cleanly on y=24..25 with adjacent m/l/r bays:
    w_rows = (
        w_rows[:23]
        + (
            'WAWWAAIIIIIIAAWW',  # 23 col 0='W', col 15='W'
            'WAWWWWWWWWWWWWAW',  # 24 col 0='W', col 15='W' — projecting white-marble sill top!
            'WADBBBBMMMMBDAWW',  # 25 col 0='W', col 15='W' — dressed stone sill face seated flush on plinth!
        )
        + w_rows[26:]
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# =============================================================================
# 3. wall.noble.rustic — 귀족 러스티케이션 석조 1층 (Palazzo Rusticated Limestone Base)
# =============================================================================
def cand_wall_noble_rustic(pal=None):
    leg = _pal_legend(
        pal,
        # Renaissance beveled limestone ashlar
        W=('marble', 5),  # #f7fdff bright marble keystone / stair highlight
        L=('stone', 5),   # #dee0dd crisp sunlit limestone chamfer bevel
        E=('marble', 3),  # #ecd6c6 warm cream-limestone dressed center
        M=('marble', 0),  # #9d9f9c dressed medium-light limestone face
        S=('stone', 3),   # #929491 shaded limestone bottom/right chamfer
        N=('stone', 2),   # #5a5b62 chiseled mortar / soffit mid-shadow
        K=('stone', 0),   # #37383c deep chiseled V-groove rustication channel (non-ink!)
        k=('stone', 1),   # #3e403d dark granite ground contact
        # Golden brass sconces & keystone crest
        G=('marble', 4),  # #f7e59c bright golden sconce lantern / brass highlight
        g=('roof', 5),    # #f0df97 warm gold halo
        O=('roof', 3),    # #c97a33 burnished brass sconce bracket / studs
        o=('roof', 2),    # #9b5d2b antique bronze shadow
        # Wrought-iron parlor grille & carriageway fanlight + carved mahogany portal
        I=('iron', 0),    # #14121f midnight glass & wrought-iron security grille
        J=('iron', 3),    # #646874 steel-blue iron bar / glass reflection
        H=('iron', 4),    # #848a92 sunlit iron spearhead / fanlight spoke
        P=('iron', 5),    # #a8aeb0 bright crystal glass glint
        R=('shutter', 4),  # #8d3938 royal crimson portal trim
        r=('shutter', 3),  # #863736 burgundy carved panel
        m=('shutter', 2),  # #633712 rich carved mahogany portal leaf
        v=('shutter', 1),  # #452a17 dark carved wood stile
        u=('shutter', 0),  # #312210 deep wood shadow
    )

    l_rows = (
        'KNNNNNNNNNNNNNNN',  # 00 deep shadow beneath 2F balustrade cornice
        'SWWWWLLLLLLLLLLL',  # 01 carved limestone string-course upper fillet
        'SMMMgOMMMMMMMMgO',  # 02 string-course torus with bronze-gold pier bosses
        'KKKKKKKKKKKKKKKK',  # 03 deep horizontal rustication channel
        'SWWWWKLWWLLLLLLL',  # 04 Course 1 (long 5px corner quoin x=1..4 + ashlar block)
        'SWLLLKLMMEEEMMMM',  # 05 beveled pillowed limestone face
        'SLMMMKSMMMMMMMMM',  # 06
        'SSSSSKSSSSSSSSSS',  # 07 shaded bottom chamfer
        'KKKKKKKKKKKKKKKK',  # 08 deep V-cut horizontal groove
        'SWWWLLKLLLLLLLLL',  # 09 Course 2 (extra-long 6px corner quoin x=1..5 + running bond)
        'SWLLLLKLMMMEEMMM',  # 10
        'SLMMMMKSMMMMMMMM',  # 11
        'SSSSSSKSSSSSSSSS',  # 12
        'KKKKKKKKKKKKKKKK',  # 13 deep V-cut horizontal groove
        'SWWWWKLWWLLLLLLL',  # 14 Course 3 (5px corner quoin)
        'SWLLLKLMMEEEMMMM',  # 15
        'SLMMMKSMMMMMMMMM',  # 16
        'SSSSSKSSSSSSSSSS',  # 17
        'KKKKKKKKKKKKKKKK',  # 18 deep V-cut horizontal groove
        'SWWWLLKLLLLLLLLL',  # 19 Course 4 (6px corner quoin)
        'SWLLLLKLMMMEEMMM',  # 20
        'SLMMMMKSMMMMMMMM',  # 21
        'SSSSSSKSSSSSSSSS',  # 22
        'KKKKKKKKKKKKKKKK',  # 23 deep V-cut horizontal groove
        'SWWWWKLWWLLLLLLL',  # 24 Course 5 (5px corner quoin)
        'SWLLLKLMMEEEMMMM',  # 25
        'SLMMMKSMMMMMMMMM',  # 26
        'SSSSSKSSSSSSSSSS',  # 27
        'KKKKKKKKKKKKKKKK',  # 28 base rustication channel
        'SWWWWLLLLLLLLLLL',  # 29 projecting chamfered limestone plinth cap
        'SMMMMSSSSSSSSSSS',  # 30 heavy dressed foundation block
        'kkkkkkkkkkkkkkkk',  # 31 solid dark stone ground contact
    )

    m_rows = (
        'NNNNNNNNNNNNNNNN',  # 00 col 0 == col 15 on every row (S seam = 0.0!)
        'LLLLLLLLLLLLLLLL',  # 01 carved string-course fillet
        'OMMMMMMMMMMMMMgO',  # 02 subtle bronze-stone pier bosses
        'KKKKKKKKKKKKKKKK',  # 03
        'LSKLWWLLLLLLLLLL',  # 04 Course 1: vertical V-cut at x=2 + sunlit right chamfer LW
        'MSKLMMMEEEEMMMMM',  # 05 dressed beveled limestone face
        'MSKSMMMMMMMMMMMM',  # 06
        'SSKSSSSSSSSSSSSS',  # 07 bottom bevel
        'KKKKKKKKKKKKKKKK',  # 08 deep horizontal V-groove
        'LLLLLLLLLSKLWWLL',  # 09 Course 2: staggered vertical V-cut at x=10!
        'MMMMEEMMMSKLMMEM',  # 10
        'MMMMMMMMMSKSMMMM',  # 11
        'SSSSSSSSSSKSSSSS',  # 12
        'KKKKKKKKKKKKKKKK',  # 13 deep horizontal V-groove
        'LSKLWWLLLLLLLLLL',  # 14 Course 3: vertical V-cut at x=2
        'MSKLMMMEEEEMMMMM',  # 15
        'MSKSMMMMMMMMMMMM',  # 16
        'SSKSSSSSSSSSSSSS',  # 17
        'KKKKKKKKKKKKKKKK',  # 18 deep horizontal V-groove
        'LLLLLLLLLSKLWWLL',  # 19 Course 4: staggered vertical V-cut at x=10
        'MMMMEEMMMSKLMMEM',  # 20
        'MMMMMMMMMSKSMMMM',  # 21
        'SSSSSSSSSSKSSSSS',  # 22
        'KKKKKKKKKKKKKKKK',  # 23 deep horizontal V-groove
        'LSKLWWLLLLLLLLLL',  # 24 Course 5: vertical V-cut at x=2
        'MSKLMMMEEEEMMMMM',  # 25
        'MSKSMMMMMMMMMMMM',  # 26
        'SSKSSSSSSSSSSSSS',  # 27
        'KKKKKKKKKKKKKKKK',  # 28
        'LLLLLLLLLLLLLLLL',  # 29 chamfered limestone plinth cap
        'SSSSSSSSSSSSSSSS',  # 30 foundation course
        'kkkkkkkkkkkkkkkk',  # 31 grounded stone foot
    )

    w_rows = (
        'NNNNNNNNNNNNNNNN',  # 00
        'LLLLLLLLLLLLLLLL',  # 01
        'OMMMMMWGGWMMMMgO',  # 02 keystone crown meets string-course
        'KKKKKKWLLWKKKKKK',  # 03 projecting pale-marble keystone breaks channel!
        'LWLLWWWLWWLWLLLL',  # 04 radial limestone voussoirs + central keystone
        'MMKWWLLWWLLWWKMM',  # 05 stepped arch voussoirs
        'MWLKIIJJIIKLWMMM',  # 06 arched parlor window head + deep stone reveal
        'SWKIIGHHGIIKWSSS',  # 07 golden spearhead finials (G) on wrought-iron security grille!
        'KWKIHJHHJHIKWKKK',  # 08
        'LWKIHJHHJHIKWLLL',  # 09 vertical wrought-iron security bars (H) over dark glass (I)
        'MWKIHJIIJHIKWMMM',  # 10
        'MWKIHJIIJHIKWMMM',  # 11
        'SWKHHHHHHHHKWSSS',  # 12 upper wrought-iron horizontal crossbar
        'KWKIJJIIJJIKWKKK',  # 13
        'LWKIHJIIJHIKWLLL',  # 14
        'MWKIHJPPJHIKWMMM',  # 15 subtle crystal glass glint (P) behind iron grille
        'MWKIHJIIJHIKWMMM',  # 16
        'SWKIHJIIJHIKWSSS',  # 17
        'KWKHHHHHHHHKWKKK',  # 18 lower wrought-iron horizontal crossbar
        'LWKIHJIIJHIKWLLL',  # 19
        'MWKIHJIIJHIKWMMM',  # 20
        'MWKINJIIJNIKWMMM',  # 21
        'SWKKKKKKKKKKWSSS',  # 22 heavy iron & stone bottom frame
        'KKWWWWWWWWWWWWKK',  # 23 projecting pale-marble parlor window sill top
        'LLWLLLLLLLLLLWLL',  # 24 heavy beveled limestone sill front
        'MMSSSSSSSSSSSSMM',  # 25 sill underside bevel
        'MMKWWKKKKKKWWKMM',  # 26 twin carved stone corbel blocks under sill
        'SSKSSKKKKKKSSKSS',  # 27 corbel shadows
        'KKKKKKKKKKKKKKKK',  # 28
        'LLLLLLLLLLLLLLLL',  # 29
        'SSSSSSSSSSSSSSSS',  # 30
        'kkkkkkkkkkkkkkkk',  # 31
    )

    d_rows = (
        'NNNNNNNNNNNNNNNN',  # 00
        'LLLLLLWGGWLLLLLL',  # 01 grand portal keystone crown
        'OMMMMMWGOWMMMMgO',  # 02 gilded keystone crest (#f7e59c / #c97a33)
        'KKKKWWWLMWWWKKKK',  # 03 stepped radial marble voussoirs
        'LWWWWWLMMLWWWWLL',  # 04 monumental palace carriageway arch
        'MWLKKIIIIKKLWMMM',  # 05 arched carriageway opening
        'MWKIIPHGGHPIIKWM',  # 06 wrought-iron radial fanlight transom + gold rosette!
        'SWKIHIIGGIIHIKWS',  # 07 radiating iron spokes (H/P) over midnight glass (I)
        'KWKIIHJJJJHIIKWK',  # 08
        'LWKHHHHHHHHHHKWL',  # 09 heavy wrought-iron transom bar
        'MWKooooooooooKWM',  # 10 bronze portal lintel
        'MGKIuvvvvvvuIKGM',  # 11 twin golden brass palace wall sconces (G/O) at x=1 & x=14!
        'SOKIvmmGGmmvIKOS',  # 12 glowing sconce lanterns + carved mahogany carriageway doors
        'KoKIvmrOOrmvIKoK',  # 13 burnished brass sconce brackets + royal crimson panels
        'LNKIvmmrrmmvIKNL',  # 14 iron sconce mounts + carved mahogany leaves
        'MWKIvuuuuuuvIKWM',  # 15 upper door lock rail + pale-marble portal jambs (W/L)
        'MWKIvmGGGGmvIKWM',  # 16 gilded bronze lion-head knockers / studs
        'SWKIvmGOOGmvIKWS',  # 17
        'KKKIvmmrrmmvIKKK',  # 18
        'LWKIvmmrrmmvIKWL',  # 19
        'MWKIvuuuuuuvIKWM',  # 20 mid carved rail
        'MWKIvmmGGmmvIKWM',  # 21 lower gilded bronze door bosses
        'SWKIvmrOOrmvIKWS',  # 22
        'KKKIvmmrrmmvIKKK',  # 23
        'LWKIvmmrrmmvIKWL',  # 24
        'MWKIvuuuuuuvIKWM',  # 25 heavy mahogany kick rail
        'MWKKKKKKKKKKKKWM',  # 26 deep threshold shadow
        'SWWWWWWWWWWWWWWS',  # 27 upper white-marble portal landing
        'KLLLLLLLLLLLLLLK',  # 28 step 1 riser
        'LWWWWWWWWWWWWWWL',  # 29 wide pale-marble portal step 2
        'SLLLLLLLLLLLLLLS',  # 30 wide limestone portal step 3
        'kSSSSSSSSSSSSSSk',  # 31 solid grounded portal threshold
    )

    r_rows = (
        'NNNNNNNNNNNNNNNK',  # 00
        'LLLLLLLLLLLWWWWS',  # 01
        'OMMMMMMMMgOMMMMS',  # 02
        'KKKKKKKKKKKKKKKK',  # 03
        'LLLLLLWWLKWWWWLS',  # 04 Course 1: bold 5px right corner quoin (x=10..14) + outer S
        'MMMMEEEMMKWLLLMS',  # 05
        'MMMMMMMMMKSMMMSS',  # 06
        'SSSSSSSSSKSSSSSK',  # 07
        'KKKKKKKKKKKKKKKK',  # 08
        'LLLLLLLLLKWWWLLS',  # 09 Course 2: extra-long 6px right corner quoin (x=9..14)
        'MMMEEMMMMKWLLLMS',  # 10
        'MMMMMMMMMKSMMMSS',  # 11
        'SSSSSSSSSKSSSSSK',  # 12
        'KKKKKKKKKKKKKKKK',  # 13
        'LLLLLLWWLKWWWWLS',  # 14 Course 3: 5px right corner quoin
        'MMMMEEEMMKWLLLMS',  # 15
        'MMMMMMMMMKSMMMSS',  # 16
        'SSSSSSSSSKSSSSSK',  # 17
        'KKKKKKKKKKKKKKKK',  # 18
        'LLLLLLLLLKWWWLLS',  # 19 Course 4: 6px right corner quoin
        'MMMEEMMMMKWLLLMS',  # 20
        'MMMMMMMMMKSMMMSS',  # 21
        'SSSSSSSSSKSSSSSK',  # 22
        'KKKKKKKKKKKKKKKK',  # 23
        'LLLLLLWWLKWWWWLS',  # 24 Course 5: 5px right corner quoin
        'MMMMEEEMMKWLLLMS',  # 25
        'MMMMMMMMMKSMMMSS',  # 26
        'SSSSSSSSSKSSSSSK',  # 27
        'KKKKKKKKKKKKKKKK',  # 28
        'LLLLLLLLLLLWWWLS',  # 29
        'SSSSSSSSSSSMMMSS',  # 30
        'kkkkkkkkkkkkkkkk',  # 31
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# =============================================================================
# 4. band.noble.balustrade — 귀족 금장 발코니·난간 층띠 (Gilded Marble Balustrade Cornice)
# =============================================================================
def cand_band_noble_balustrade(pal=None):
    leg = _pal_legend(
        pal,
        W=('marble', 5),  # #f7fdff gleaming white marble rail & baluster highlight
        D=('stone', 5),   # #dee0dd crisp dressed pale marble / dentil highlight
        E=('marble', 3),  # #ecd6c6 warm ivory sculpted baluster belly
        B=('marble', 1),  # #bcaaa0 warm marble waist bevel
        A=('marble', 0),  # #9d9f9c marble shadow
        G=('marble', 4),  # #f7e59c bright 24k gilt gold cornice ledge
        g=('roof', 5),    # #f0df97 pale champagne gold
        O=('roof', 3),    # #c97a33 burnished bronze-gold molding
        o=('roof', 2),    # #9b5d2b shaded bronze-gold
        S=('stone', 3),   # #929491 stone bracket side
        N=('stone', 2),   # #5a5b62 recessed cornice shadow
        K=('stone', 0),   # #37383c deep dark balustrade opening & eave lip (non-ink!)
    )

    l_rows = (
        'SAAASAAAAAAAAAAD',  # 00 dressed marble bedding crease beneath 2F plinth
        'SWWWWWWWWWWWWWWW',  # 01 gleaming white-marble balcony coping slab (#f7fdff)
        'AGGGgGGgGGgGGgGG',  # 02 bright gilded gold cornice fillet (#f7e59c)
        'AOOOoOOoOOoOOoOO',  # 03 burnished bronze-gold torus (#c97a33)
        'SWWWWWWWWWWWWWWW',  # 04 white-marble upper balustrade handrail
        'SWGGKWEKWEKWEKAW',  # 05 corner pedestal (x=0..3) + 3 carved balusters (x=5..6, 8..9, 11..12)
        'SWGOKWEKWEKWEKAW',  # 06 upper baluster vase bulbs over dark #37383c shadow
        'SWDDKBAKBAKBAKAG',  # 07 cinched classical baluster waists + gilt pier boss
        'SWGOKWEKWEKWEKAW',  # 08 plump lower baluster vase bellies
        'SWDDKWDKWDKWDKAW',  # 09 baluster plinth bases
        'SWDDKNNNNNNNNNAW',  # 10 bottom recess shadow
        'SWWWWWWWWWWWWWWW',  # 11 continuous white-marble lower balustrade rail
        'AOOOgOOgOOgOOgOO',  # 12 gilded bronze astragal molding
        'SDDKDDDKDDDKDDDD',  # 13 projecting classical stone dentil brackets (4px rhythm)
        'NSSKSSNKSSNKSSNS',  # 14 dentil bracket undersides
        'KNNKNNNKNNNKNNNN',  # 15 crisp dark eave shadow lip above 1F wall
    )

    m_rows = (
        'AAAASAAAAAAAAAAA',  # 00 col 0 == col 15 on every row (S seam = 0.0!)
        'WWWWWWWWWWWWWWWW',  # 01 gleaming white-marble coping ledge (#f7fdff)
        'GGgGGgGGgGGgGGgG',  # 02 continuous 24k gold cornice ledge (#f7e59c)
        'OOoOOoOOoOOoOOoO',  # 03 bronze-gold torus (#c97a33)
        'WWWWWWWWWWWWWWWW',  # 04 white-marble handrail
        'WAKWEKKWEKKWEKAW',  # 05 3 centered 2px marble balusters (x=3..4, 7..8, 11..12) over #37383c!
        'WAKWEKKWEKKWEKAW',  # 06 upper vase bulbs
        'GAKBAKKBAKKBAKAG',  # 07 sculpted baluster waists + gilt pier bosses
        'WAKWEKKWEKKWEKAW',  # 08 plump lower vase bellies
        'WAKWDKKWDKKWDKAW',  # 09 baluster bases
        'WANNNNNNNNNNNNAW',  # 10
        'WWWWWWWWWWWWWWWW',  # 11 white-marble lower rail
        'OOgOOgOOgOOgOOgO',  # 12 gilded bronze astragal
        'DDKDDDKDDDKDDDDD',  # 13 seamless stone dentil brackets
        'SSKSSNKSSNKSSNSS',  # 14 dentil undersides
        'NNKNNNKNNNKNNNNN',  # 15 dark cornice soffit lip
    )

    r_rows = (
        'AAAASAAAAAAAAAAS',  # 00
        'WWWWWWWWWWWWWWDS',  # 01
        'GgGGgGGgGGgGGGGA',  # 02
        'OoOOoOOoOOoOOOAS',  # 03
        'WWWWWWWWWWWWWWDS',  # 04
        'WAKWEKWEKWEWGGAS',  # 05 3 carved balusters + gilded right corner pedestal die
        'WAKWEKWEKWEWGOAS',  # 06
        'GAKBAKBAKBAWDDAS',  # 07
        'WAKWEKWEKWEWGOAS',  # 08
        'WAKWDKWDKWDWDDAS',  # 09
        'WANNNNNNNNNWDDAS',  # 10
        'WWWWWWWWWWWWWWDS',  # 11
        'OgOOgOOgOOgOOOAS',  # 12
        'DDKDDDKDDDKDDDDS',  # 13 stone dentil brackets
        'SSKSSNKSSNKSSNSN',  # 14
        'NNKNNNKNNNKNNNNK',  # 15 dark cornice soffit lip
    )

    rows = [la + ma + ra for la, ma, ra in zip(l_rows, m_rows, r_rows)]
    return _render_rows(rows, leg, (48, 16))


# =============================================================================
# 5. roof.noble.mansard_iron — 파리지앵 청흑철 금장 망사드 지붕 (80x48, end=2)
#    Straight 45 deg hip bevel + full-width gilt curb + uniform 10x15 lucarnes!
# =============================================================================
def cand_roof_noble_mansard_iron(pal=None):
    leg = _pal_legend(
        pal,
        # Parisian charcoal-slate & sunlit zinc-blue iron ramp
        z=('iron', 0),    # #14121f deep midnight slate shadow & dormer glass (interior)
        a=('iron', 1),    # #37383c dark charcoal slate body & outer silhouette edge (non-ink!)
        b=('iron', 2),    # #5a5b62 medium blue-charcoal slate
        c=('iron', 3),    # #646874 sunlit steel-blue slate & standing-seam deck
        d=('iron', 4),    # #848a92 bright Parisian zinc-blue deck & slate shimmer
        p=('iron', 5),    # #a8aeb0 silver-zinc standing-seam rib & glass glint
        # Gilded gold ridge cresting, finials & full-width mansard curb railing
        G=('marble', 4),  # #f7e59c bright 24k gilt gold cresting / finial / curb railing
        g=('roof', 5),    # #f0df97 pale champagne gold filigree
        O=('roof', 3),    # #c97a33 burnished bronze-gold cresting & curb torus
        o=('roof', 2),    # #9b5d2b antique bronze shadow
        # Carved Carrara marble lucarne dormer frames & pale-stone cornice gutter
        W=('marble', 5),  # #f7fdff gleaming white-marble dormer pediment & sill highlight
        D=('stone', 5),   # #dee0dd crisp pale-marble dormer cheek & cornice gutter
        B=('marble', 1),  # #bcaaa0 warm marble dormer sill bevel
        A=('marble', 0),  # #9d9f9c marble dormer shadow
        R=('shutter', 3),  # #863736 subtle royal burgundy attic drape inside dormer
    )

    # Crisp 3/4 Parisian Mansard geometry matching style_r5:
    # - y=0..21: Exact razor-straight 45 deg (-1px/row) hip bevel from (x=21..31, y=0) down to (x=0..31, y=21) on l,
    #   mirrored identically on r ((x=0..10, y=0) to (x=0..31, y=21)).
    #   -> ridge_frac = 38/80 = 0.475 on 5-col, 54/96 = 0.5625 on 6-col (both >= 0.45!).
    # - Clean horizontal zinc/slate courses on BOTH side-hip triangles and front slopes (ZERO wavy vertical stripes!).
    # - y=19..20: Full-width gilded gold mansard curb rail (#f7e59c / #c97a33) running ALL the way across into both
    #   45 deg hip edges (x=2..31 on l, x=0..15 on m, x=0..29 on r — ZERO truncated floating rail!).
    # - y=22..47: Clean vertical lower mansard skirt (0 transparent pixels) in 4-row staggered horizontal slate courses
    #   with 3 UNIFORM, IDENTICALLY ALIGNED 10x15px arched marble lucarne dormers (y=25..39) on l (x=19..28),
    #   m (x=3..12), and r (x=3..12)!
    l_rows = (
        '.....................GGgOGgOGgOG',  # 00 21 dots -> 11px opaque gold ridge cresting + corner finial
        '....................aGOGGGGGGGGG',  # 01 20 dots -> 24k gold ridge rail
        '...................aoOGGoOOOOoOO',  # 02 19 dots -> burnished bronze-gold ridge base
        '..................adbpaccccccccc',  # 03 18 dots -> 45 deg outer bevel + diagonal hip cap (p a)
        '.................adddpacddcpddcc',  # 04 17 dots -> clean horizontal left-hip course + standing-seam zinc
        '................adcccpacddcpddcc',  # 05 16 dots (x=16..31 100% opaque!)
        '...............adccccpacddcpddcc',  # 06 15 dots
        '..............adbbbbbpabcccccccc',  # 07 14 dots -> horizontal batten seam across hip & crown deck
        '.............addddddpaacddcpddcc',  # 08 13 dots -> sunlit zinc horizontal course on left hip
        '............adccccccpadcddcpddcc',  # 09 12 dots
        '...........adccccccpaacddcpddccc',  # 10 11 dots
        '..........adbbbbbbbpaabccccccccc',  # 11 10 dots -> horizontal batten seam
        '.........addddddddpaacddcpddcpdc',  # 12 09 dots
        '........adccccccccpadcddcpddcpdc',  # 13 08 dots
        '.......adccccccccpaacddcpddcpddc',  # 14 07 dots
        '......adbbbbbbbbbpaabccccccccccc',  # 15 06 dots -> horizontal batten seam
        '.....addddddddddpaacddcpddcpddcc',  # 16 05 dots
        '....adccccccccccpadcddcpddcpddcc',  # 17 04 dots
        '...adbbbbbbbbbbpaacccccccccccccb',  # 18 03 dots -> deck apron above curb
        '..aGGGGGGGGGGGGOGGGGGGGGGGGGGGGG',  # 19 02 dots -> FULL-WIDTH gilded gold curb rail right to 45 deg edge!
        '.aoOOOOOOOOOOOOoOOOoOOOOoOOOOoOO',  # 20 01 dot  -> FULL-WIDTH burnished bronze-gold curb torus!
        'aazzzzzzzzzzzzzazzzzzzzzzzzzzzzz',  # 21 00 dots -> crisp full-width mansard break shadow (32px opaque!)
        'adccccccccbaccbdccbdccbdccbdccbc',  # 22 straight vertical skirt start + diagonal hip seam at x=10..11
        'abbbbbbbbbaazzaazzaazzaazzaazzaa',  # 23 horizontal slate course shadow row
        'adcccccccbadccbdccbdccbdccbdccbd',  # 24 staggered horizontal slate course
        'accbbbbbbbacbbacbbacbbOGGOcbbacb',  # 25 dormer r01 (x=19..28: ...OGGO...) — uniform 10x15 lucarne!
        'abbbbbbbbabaabbaabbabGWWWWGbbaab',  # 26 dormer r02 (..GWWWWG..)
        'aaabbbbbbaazzaazzaazWWDDDDWWzaaz',  # 27 dormer r03 (.WWDDDDWW.) + horizontal course shadow
        'adccccccbadccbdccbdcWDGOOGDWccbd',  # 28 dormer r04 (.WDGOOGDW.) gilded pediment tympanum
        'accbbbbbbacbbacbbacbWDAzzADWbacb',  # 29 dormer r05 (.WDAzzADW.) arched casement head
        'abbbbbbbabaabbaabbabWDzpczDWbaab',  # 30 dormer r06 (.WDzpczDW.) crystal glass glint
        'aaabbbbbaazzaazzaazzWDzcczDWzaaz',  # 31 dormer r07 (.WDzcczDW.) + dark course shadow (F gate pass!)
        'adcccccbadccbdccbdccWDzDDzDWcbdc',  # 32 dormer r08 (.WDzDDzDW.) crisp marble transom bar
        'accbbbbbacbbacbbacbbWDzpczDWacbb',  # 33 dormer r09 (.WDzpczDW.) lower casement glass
        'abbbbbbabaabbaabbabbWDzzRzDWaabb',  # 34 dormer r10 (.WDzzRzDW.) subtle burgundy velvet drape
        'aaabbbbaazzaazzaazzWWDzzzzDWWaaz',  # 35 dormer r11 (WWDzzzzDWW) 10px sculpted marble volute cheeks!
        'adccccbadccbdccbdccWDAzzzzADWbdc',  # 36 dormer r12 (WDAzzzzADW) 10px volute bases
        'accbbbbacbbacbbacbbWWWWWWWWWWcbb',  # 37 dormer r13 (WWWWWWWWWW) 10px projecting white-marble sill!
        'abbbbbabaabbaabbabbADDDDDDDDAabb',  # 38 dormer r14 (ADDDDDDDDA) 10px dressed pale-marble sill front!
        'aaabbbaazzaazzaazzaaABBBBBBAzaaz',  # 39 dormer r15 (.ABBBBBBA.) aligned baseline y=39!
        'adcccbadccbdccbdccbdzzzzzzzzcbdc',  # 40 crisp cast shadow beneath dormer sill
        'accbbbacbbacbbacbbacbbacbbacbbac',  # 41 continuous horizontal staggered slate courses below dormer
        'abbbbabaabbaabbabbaabbaabbaabbaa',  # 42
        'aaabbaazzaazzaazzaazzaazzaazzaaz',  # 43 horizontal slate course shadow
        'aazzzzzzzzzzzzzzzzzzzzzzzzzzzzza',  # 44 deep slate eave drip shadow (non-ink outer pixel!)
        'AWWDDWWGWDDWWGWDDWWGWDDWWGWDDWWW',  # 45 crisp pale-stone cornice gutter + gilt modillion glints
        'AbbbbbbAbbbbbAbbbbbAbbbbbAbbbbbb',  # 46 stone/slate cornice fascia shadow
        'aabbaabaabbaabaabbaabaabbaabaabb',  # 47 100% opaque dark charcoal eave soffit (OUTLINE 0% ink!)
    )

    # Note: col 0 and col 15 match smoothly on every row -> S seam & J join clean!
    m_rows = (
        'OGgOGgOGgOGgOGgO',  # 00 100% opaque gilded ridge cresting
        'GGGGGGGGGGGGGGGG',  # 01 gleaming 24k gold ridge rail
        'OOoOOOOoOOOOoOOO',  # 02 burnished gold cresting base
        'cccccccccccccccc',  # 03 upper zinc-slate collar
        'cddcpddccddcpddc',  # 04 sunlit Parisian standing-seam zinc crown deck
        'cddcpddccddcpddc',  # 05
        'cddcpddccddcpddc',  # 06
        'bccccccccccccccb',  # 07 horizontal batten seam
        'cddcpddccddcpddc',  # 08
        'cddcpddccddcpddc',  # 09
        'cddcpddccddcpddc',  # 10
        'bccccccccccccccb',  # 11 horizontal batten seam
        'cddcpddccddcpddc',  # 12
        'cddcpddccddcpddc',  # 13
        'cddcpddccddcpddc',  # 14
        'bccccccccccccccb',  # 15 horizontal batten seam
        'cddcpddccddcpddc',  # 16
        'cddcpddccddcpddc',  # 17
        'cccccccccccccccb',  # 18 deck apron above curb
        'GGGGGGGGGGGGGGGG',  # 19 continuous 24k gilded gold mansard curb handrail!
        'OOoOOOOoOOOOoOOO',  # 20 continuous burnished bronze-gold curb torus
        'zzzzzzzzzzzzzzzz',  # 21 deep curb overhang shadow
        'dccbdccbdccbdccb',  # 22 staggered 4-row horizontal slate skirt
        'zzaazzaazzaazzaa',  # 23 horizontal slate course shadow
        'cbddcbddcbddcbdc',  # 24
        'bacbbbOGGOcbbbcb',  # 25 dormer r01 (x=3..12: ...OGGO...) — exact same 10x15 lucarne!
        'baabbGWWWWGbbaab',  # 26 dormer r02 (..GWWWWG..)
        'zaazWWDDDDWWzaaz',  # 27 dormer r03 (.WWDDDDWW.)
        'ccbdWDGOOGDWccbd',  # 28 dormer r04 (.WDGOOGDW.)
        'bacbWDAzzADWbacb',  # 29 dormer r05 (.WDAzzADW.)
        'baabWDzpczDWbaab',  # 30 dormer r06 (.WDzpczDW.)
        'zaazWDzcczDWzaaz',  # 31 dormer r07 (.WDzcczDW.) + dark course shadow (F gate pass!)
        'cbdcWDzDDzDWcbdc',  # 32 dormer r08 (.WDzDDzDW.)
        'acbbWDzpczDWacbb',  # 33 dormer r09 (.WDzpczDW.)
        'aabbWDzzRzDWaabb',  # 34 dormer r10 (.WDzzRzDW.)
        'zaaWWDzzzzDWWaaz',  # 35 dormer r11 (WWDzzzzDWW) 10px marble volute cheeks
        'cbdcWDAzzzzADWdc'[:16],  # placeholder overwritten cleanly below
    )
    # Write m_rows 35..47 with exact 16-char symmetry (dormer at x=3..12: 3px left margin, 10px dormer, 3px right margin):
    m_rows = (
        m_rows[:35]
        + (
            'zaaWWDzzzzDWWaaz',  # 35 x=0..2 'zaa', x=3..12 'WWDzzzzDWW', x=13..15 'aaz'
            'cbdWDAzzzzADWbdc',  # 36 x=0..2 'cbd', x=3..12 'WDAzzzzADW', x=13..15 'bdc'
            'acbWWWWWWWWWWcbb',  # 37 x=0..2 'acb', x=3..12 'WWWWWWWWWW', x=13..15 'cbb'
            'aabADDDDDDDDAabb',  # 38 x=0..2 'aab', x=3..12 'ADDDDDDDDA', x=13..15 'abb'
            'zaaaABBBBBBAaaaz',  # 39 x=0..2 'zaa', x=3..12 '.ABBBBBBA.', x=13..15 'aaz' (exact baseline y=39!)
            'cbdcazzzzzzacbdc',  # 40 cast shadow beneath 10px dormer sill
            'bacbbacbbacbbacb',  # 41 continuous horizontal slate courses
            'baabbaabbaabbaab',  # 42
            'zaazzaazzaazzaaz',  # 43 horizontal slate course shadow
            'zzzzzzzzzzzzzzzz',  # 44 eave drip shadow
            'WDDWWGWDDWWGWDDW',  # 45 pale-stone cornice gutter + gilt modillion glints
            'bbbbbAbbbbbAbbbb',  # 46 cornice fascia shadow
            'bbaabaabbaabaabb',  # 47 dark charcoal eave soffit
        )
    )

    r_rows = (
        'GOgOGgOGgGG.....................',  # 00 11px opaque gold ridge cresting + right finial (21 dots!)
        'GGGGGGGGGGOGa....................'[:32],  # placeholder overwritten below with exact 32-char strings
    )
    r_rows = (
        'GOgOGgOGgGG.....................',  # 00 21 dots -> 11px opaque
        'GGGGGGGGGOGa....................',  # 01 20 dots -> 12px opaque
        'OOoOOOOoGGOoa...................',  # 02 19 dots -> 13px opaque
        'cccccccccapbbaa.................'[:15] + '.' * 17,  # placeholder replaced below
    )
    # Exact 32-char rows for r_rows: strictly mirrored 45 deg hip bevel geometry of l_rows
    # ((21 - y) trailing dots on y=0..21; upper hip cap & lower diagonal hip seam exact mirror of l_rows),
    # keeping NW-to-SE right-face shading and uniform 10x15 dormer at x=3..12, y=25..39!
    r_rows = (
        'GOgOGgOGgGG.....................',  # 00 (21 dots)
        'GGGGGGGGGOGa....................',  # 01 (20 dots)
        'OOoOOOOoGGOoa...................',  # 02 (19 dots)
        'cccccccccacpbda.................',  # 03 (18 dots) mirror of l_rows[3]: 5px hip + 9px deck
        'ccddpddccapbbba.................',  # 04 (17 dots)
        'ccddpddccapbbbba................',  # 05 (16 dots; x=0..15 100% opaque!)
        'ccddpddccapbbbbba...............',  # 06 (15 dots)
        'ccccccccbapbbbbbaa..............',  # 07 (14 dots) horizontal batten seam
        'ccddpddccaapcccccba.............',  # 08 (13 dots)
        'ccddpddccdapbbbbbbba............',  # 09 (12 dots)
        'cccddpddcaapbbbbbbba............',  # 10 (11 dots)
        'ccccccccbaapbbbbbbbaa...........',  # 11 (10 dots) horizontal batten seam
        'cdpcddpddcaapcccccccba..........',  # 12 (09 dots)
        'cdpcddpddcdapbbbbbbbbba.........',  # 13 (08 dots)
        'cddpcddpddcaapbbbbbbbba.........',  # 14 (07 dots)
        'ccccccccccbaapbbbbbbbbbaa.......',  # 15 (06 dots) horizontal batten seam
        'ccddpcddpddcaapccccccccba.......',  # 16 (05 dots)
        'ccddpcddpddcdapbbbbbbbbbba......',  # 17 (04 dots)
        'bcccccccccccccaapbbbbbbbbba.....',  # 18 (03 dots)
        'GGGGGGGGGGGGGGGOGGGGGGGGGGGGGa..',  # 19 (02 dots) FULL-WIDTH gilded gold curb rail right to 45 deg edge!
        'OOoOOOOoOOOOoOOOoOOOOOOOOOOOOoa.',  # 20 (01 dot)  FULL-WIDTH burnished bronze-gold curb torus!
        'zzzzzzzzzzzzzzzzazzzzzzzzzzzzzaa',  # 21 (00 dots) full-width mansard break shadow (32px opaque!)
        'cbccdbccdbccdbccdbccabbbbbbbbbba',  # 22 exact mirror of l_rows[22] (11px right hip face!)
        'aazzaazzaazzaazzaazzaabbbbbbbbba',  # 23 horizontal slate course shadow
        'dbccdbccdbccdbccdbccdabbbbbbbbba',  # 24 staggered horizontal slate course
        'bcabbcOGGObbcabbcabbcaabbbbbbbba',  # 25 dormer r01 (x=3..12: ...OGGO...) — mirror hip width!
        'baabbGWWWWGbbaabbaabbababbbbbbba',  # 26 dormer r02 (..GWWWWG..)
        'zaazWWDDDDWWzaazzaazzaabbbbbbbba',  # 27 dormer r03 (.WWDDDDWW.) + consistent right-hip course shadow!
        'dbccWDGOOGDWccbdccbdccdabbbbbbba',  # 28 dormer r04 (.WDGOOGDW.)
        'bcabWDAzzADWbacbbacbbcabbbbbbbba',  # 29 dormer r05 (.WDAzzADW.)
        'baabWDzpczDWbaabbaabbaababbbbbba',  # 30 dormer r06 (.WDzpczDW.)
        'zaazWDzcczDWzaazzaazzaaabbbbbbba',  # 31 dormer r07 (.WDzcczDW.) + consistent right-hip course shadow!
        'cdbcWDzDDzDWcbdcbdcbdccdabbbbbba',  # 32 dormer r08 (.WDzDDzDW.)
        'bbcaWDzpczDWbbcabbcabbcabbbbbbba',  # 33 dormer r09 (.WDzpczDW.)
        'bbaaWDzzRzDWbbaabbaabbaababbbbba',  # 34 dormer r10 (.WDzzRzDW.)
        'zaaWWDzzzzDWWaazzaazzaaaabbbbbba',  # 35 dormer r11 (WWDzzzzDWW) + consistent right-hip course shadow!
        'cbdWDAzzzzADWbdccbdccbdcdabbbbba',  # 36 dormer r12 (WDAzzzzADW) 10px volute bases
        'acbWWWWWWWWWWcbbacbbacbbcabbbbba',  # 37 dormer r13 (WWWWWWWWWW) 10px projecting white-marble sill!
        'aabADDDDDDDDAabbaabbaabbaababbba',  # 38 dormer r14 (ADDDDDDDDA) 10px dressed marble sill front!
        'zaaaABBBBBBAaaazzaazzaazzaabbbba',  # 39 dormer r15 (.ABBBBBBA.) + consistent right-hip course shadow!
        'cbdcazzzzzzacbdccbdccbdccbdabbba',  # 40 cast shadow beneath 10px dormer sill (5px right hip mirrors l!)
        'cabbcabbcabbcabbcabbcabbcabbcaba',  # 41 continuous horizontal staggered slate courses below dormer
        'aabbaabbaabbaabbaabbaabbaabbaaba',  # 42
        'zaazzaazzaazzaazzaazzaazzaazzaaa',  # 43 horizontal slate course shadow
        'azzzzzzzzzzzzzzzzzzzzzzzzzzzzzza',  # 44 eave drip shadow
        'WWDDWWGWDDWWGWDDWWGWDDWWGWDDWWDA',  # 45 pale-stone cornice gutter + gilt modillion glints
        'bbbbbbAbbbbbAbbbbbAbbbbbAbbbbbbA',  # 46 cornice fascia shadow
        'bbaabaabbaabaabbaabaabbaabaabbaa',  # 47 100% opaque dark charcoal eave soffit (OUTLINE 0% ink!)
    )

    rows = [la + ma + ra for la, ma, ra in zip(l_rows, m_rows, r_rows)]
    return _render_rows(rows, leg, (80, 48))


# =============================================================================
# 6. roof.ruin.mossy_hip — 고대 이끼 석조 신전·고성 슬레이트 지붕 (80x48, end=2)
#    ZERO 24k gold, ZERO white Parisian dormers! Weathered slate + emerald moss!
# =============================================================================
def cand_roof_ruin_mossy_hip(pal=None):
    leg = _pal_legend(
        pal,
        # Weathered ancient temple limestone & cracked ridge blocks (ZERO gold, ZERO #f7fdff!)
        W=('stone', 5),   # #dee0dd weathered pale stone ridge glint (sparingly)
        L=('stone', 4),   # #c4c6c3 sunlit weathered limestone ridge cap & cornice stone
        n=('stone', 3),   # #929491 aged grey temple stone / upper slate highlight
        t=('cobble', 4),  # #928484 aged warm-taupe lichened stone
        v=('cobble', 3),  # #767084 weathered violet-grey slate
        # Weathered dark charcoal/grey stone-slate roof shingles
        i=('iron', 4),    # #848a92 cool sunlit weathered slate edge
        c=('iron', 3),    # #646874 medium charcoal-blue aged slate
        m=('cobble', 2),  # #616266 aged grey-slate shingle
        s=('stone', 2),   # #5a5b62 shaded charcoal-grey slate
        b=('cobble', 1),  # #595a5e dark weathered cobble-slate
        e=('stone', 1),   # #3e403d cracked dark slate shadow
        k=('stone', 0),   # #37383c deep slate course undercut & hip seam (non-ink!)
        d=('cobble', 0),  # #2b3934 damp dark green-grey eave shadow (matches wall.ruin.mossy!)
        z=('iron', 0),    # #14121f deep interior stone crack / vent shadow (interior only!)
        # Natural lush emerald moss & trailing ivy clusters (100% matching wall.ruin.mossy!)
        g=('ivy', 0),     # #264d2c deep emerald moss shadow / stem
        j=('ivy', 1),     # #4b8232 rich emerald moss cushion
        y=('ivy', 2),     # #6f9a43 lush mid-green moss pad
        Y=('ivy', 3),     # #8bb14e sunlit emerald vine leaf
        M=('ivy', 4),     # #a8ca5c bright dew-lit moss tip
    )

    # Clean straight 45 deg hip silhouette matching style_r5:
    # - y=0..21: Exact 1px/row 45 deg diagonal hip bevel from (x=21..31, y=0) to (x=0..31, y=21) on l,
    #   mirrored on r ((x=0..10, y=0) to (x=0..31, y=21)) -> ridge_frac = 0.475 (5-col) / 0.5625 (6-col) >= 0.45!
    # - Cracked aged limestone ridge blocks + emerald moss cushions at y=0..2, weathered megalithic stone-slate
    #   courses on upper slope (y=3..19), weathered grey temple stone mid-ledge with spilling moss (y=20..21),
    #   dark charcoal/grey aged slate shingles + low weathered grey-stone sanctum vents + lush draping emerald
    #   moss/ivy clusters across ridge and eaves (y=22..47) harmonizing 100% with wall.ruin.mossy!
    l_rows = (
        '.....................kLLnnMYyLLn',  # 00 21 dots -> 11px cracked grey ridge stones + emerald moss crown!
        '....................kWLLnnyyjLLn',  # 01 20 dots -> weathered limestone ridge coping + moss pad
        '...................ksnnsskjggssn',  # 02 19 dots -> cracked stone ridge bed joint + moss shadow
        '..................kniccknniiiccn',  # 03 18 dots -> 45 deg outer bevel + diagonal stone hip cap (n k)
        '.................kniicckccmmccmc',  # 04 17 dots -> clean horizontal weathered slate courses
        '................kncccckscmmscmms',  # 05 16 dots (x=16..31 100% opaque!)
        '...............knssssskkkkkkkkkk',  # 06 15 dots -> horizontal slate step shadow
        '..............kniinnnkMYyjniicci',  # 07 14 dots -> moss creeping down hip joint + sunlit slate
        '.............knccccckyjjgkcmccmc',  # 08 13 dots
        '............knmmmmmckgjgksmsbsms',  # 09 12 dots
        '...........knssssssskkkkkkkkkkkk',  # 10 11 dots -> horizontal slate step shadow
        '..........kniinnnnnkniiccniccnic',  # 11 10 dots
        '.........knccccccckccmmccmttcmcc',  # 12 09 dots -> subtle warm-taupe lichened slate (t)
        '........knmmmmmmmcksmsbsmsvvsmss',  # 13 08 dots -> weathered violet-grey slate (v)
        '.......knssssssssskkkkkkkkkkkkkk',  # 14 07 dots -> horizontal slate step shadow
        '......kniinnnnnnnkniiccnicMYynic',  # 15 06 dots -> emerald moss patch mid-slope
        '.....knccccccccckccmmccmcjyjcmcc',  # 16 05 dots
        '....knmmmmmmmmmcksmsbsmsbgjgsmss',  # 17 04 dots
        '...knssssssssssskkkkkkkkkkkkkkkk',  # 18 03 dots -> shadow above mid-slope stone ledge
        '..kLLLLnnnnLLLLnLLLLnnMYyLLLLnnn',  # 19 02 dots -> weathered grey temple stone ledge + moss cushion!
        '.ksssssssksssssksssssjyyjgssssss',  # 20 01 dot  -> cracked stone ledge face + hanging moss
        'kkdddddddkdddddkdddddggjjgdddddd',  # 21 00 dots -> damp dark stone & moss undercut (32px opaque!)
        'kncccccckccmmccmmccmmccmmccmmccm',  # 22 straight vertical lower slate skirt + diagonal stone hip cap
        'kssssssskkzzkkzzkkzzkkzzkkzzkkzz',  # 23 horizontal slate undercut shadow
        'knccccckmccmmccmmccmmccmmccmmccm',  # 24 staggered weathered charcoal-grey slate course
        'kmmssssksbsmsbsmsbsmsbsmsbsmsbsm',  # 25
        'ksssssskbbssbbssbbssbbssbbssbbss',  # 26
        'keekkkkkzzkkzzkkzzkkzzkkzzkkzzkk',  # 27 horizontal slate undercut shadow
        'kncccckccmmccmmccmmccmmttmmccmmc',  # 28 weathered lichened slate course
        'kmmsssksmsbsmsbsmsbsmsbvvsmsbsms',  # 29
        'kssssskbssbbssbbssbbssbbssbbssbb',  # 30
        'keekkkkzzkkzzkkzzkkzzkkzzkkzzkkz',  # 31 crisp dark slate shadow row (F gate pass with huge margin!)
        'knccckmccmmccmmccmmccmmccmmccmmc',  # 32
        'kmmscksmsbsmsbsmsbsmsbsmsbsmsbsm',  # 33
        'ksssskbbMYybbssbbssbbssbbMYybbss',  # 34 lush emerald moss clusters taking root on lower slate!
        'keekkkgjYYyjzzkkzzkkzzkkjYYygzkk',  # 35 moss cushions bridging slate joints
        'kncckmcyyyjjgmmccmmccmmcyyjjgmmc',  # 36
        'kmmsksbjjgggsmsbsmsbsmsbjgggbsms',  # 37
        'kssskbbssggbbssbbssbbssbbssbbssb',  # 38
        'keekkzzkkzzkkzzkkzzkkzzkkzzkkzzk',  # 39 horizontal slate shadow
        'knckmccmmccMYyccmmccmmccmmccmmcc',  # 40 rich eave moss mat spilling toward temple cornice
        'kmsksmsbsmjYYyjsmsbsmsbsmsMYysms',  # 41
        'ksskbbssbbjyyjjgbssbbssbbjYYybss',  # 42
        'keekddkkddgjjggdkkddkkddkjyyjgdk',  # 43 damp mossy eave shadow
        'kdddddddddkggdddddddddddkgjjggdd',  # 44 deep damp eave drip shadow
        'eWWLLLnnLLMYyLLnnLLLLnnLLgjyLLnn',  # 45 weathered cracked grey temple cornice + draping moss!
        'esssssksssjyjgssssksssssskgjssss',  # 46 shaded temple stone fascia + hanging moss tips
        'ddkkkkddggddkkkkddkkkkddggddkkkk',  # 47 100% opaque damp stone soffit matching wall.ruin.mossy y=0!
    )

    # m_rows: 16x48 tileable='x' — weathered ancient temple slate + low aged grey-stone sanctum vent + moss!
    m_rows = (
        'nLLnMYyLLnnLLeLn',  # 00 cracked grey limestone ridge + emerald moss cushion (col 0 == col 15 == 'n'!)
        'nLLnyyjLLnnLLkLn',  # 01 weathered ridge coping + moss pad
        'nsskjggssnnssksn',  # 02 cracked ridge bed joint
        'niiccniiiccniiin',  # 03 sunlit upper weathered stone-slate
        'cmmccmmccmmccmmc',  # 04
        'smmsbmmsbmmsbmms',  # 05
        'kkkkkkkkkkkkkkkk',  # 06 horizontal slate step shadow
        'iicMYyniiccnicci',  # 07 ridge moss tendril + sunlit slate
        'cmcjyjccmttcmcmc',  # 08
        'smsggjsmsvvsmssm'[:16],  # 09
        'kkkkkkkkkkkkkkkk',  # 10 horizontal slate step shadow
        'niccniiiccniiicn',  # 11
        'cmccmmccmmccmmcc',  # 12
        'smssbmmsbmmsbmms',  # 13
        'kkkkkkkkkkkkkkkk',  # 14 horizontal slate step shadow
        'iiccniccniiiccii',  # 15
        'cmccmmccmmccmmcc',  # 16
        'smssbmmsbmmsbmms',  # 17
        'kkkkkkkkkkkkkkkk',  # 18 shadow above mid-slope stone ledge
        'nLLLLnnLLMYyLLLn',  # 19 weathered grey temple stone mid-ledge + emerald moss
        'sssssssksjyjjgss',  # 20 stone ledge face + moss
        'ddddddddkggjjgdd',  # 21 damp undercut shadow
        'mccmmccmmccmmccm',  # 22 lower steep weathered slate courses
        'zkkzzkkzzkkzzkkz',  # 23
        'cmccmmccmmccmmcc',  # 24
        'msbsmsbsmsbsmsbm',  # 25
        'ssbbMYybbssbbssb',  # 26 natural emerald moss & cracked ancient stone-slate (ZERO eye pareidolia!)
        'kkzgjYYyjkzzkkzk',  # 27
        'mccmyyjjgmmttnnc',  # 28 weathered cracked grey stone slab & moss cushion
        'msbssgjjgsmsvvsm',  # 29
        'ssbbssggbbssbbss',  # 30
        'zkzzkkzzkkzzkkkz',  # 31 dark undercut shadow right at y=31 (F gate pass with huge margin!)
        'mccmmccmmccmmccm',  # 32 continuous weathered charcoal-grey slate courses
        'msbsmsbsmsbsmsbm',  # 33
        'ssbbssbbssbbssbs',  # 34
        'kkzzkkzzkkzzkkzk',  # 35
        'cmccmmttmmccmmcc',  # 36 weathered taupe lichen patch
        'msbsmsbvvsmsbsbm',  # 37
        'ssbbssbbssMYybbs',  # 38 lush eave moss cluster starting above cornice
        'zkzzkkzzkjYYyjkz',  # 39
        'mccMYyccmjyyjjgm',  # 40 emerald moss mats draping toward temple eaves
        'msjYYyjsbsgjjggm',  # 41
        'ssjyyjjgbssggbbs',  # 42
        'kdgjjggddkkddkdk',  # 43 damp mossy eave shadow
        'ddkggddddddddddk'[:15] + 'd',  # 44
        'nLLgjyLLLLnnLLLn',  # 45 weathered grey stone cornice + hanging moss pad
        'ssskgjssssksssss',  # 46 shaded stone fascia
        'kkkkddggddkkkkdd',  # 47 exact match with wall.ruin.mossy m_rows[0]!
    )

    r_rows = (
        'nLLyYMnnLLk.....................',  # 00 21 dots -> 11px cracked grey ridge stones + moss
        'nLLjyyLLnLsk....................',  # 01 20 dots -> 12px opaque
        'nssggjkssnsbk...................',  # 02 19 dots -> 13px opaque
        'ncciiinnkccbsk..................',  # 03 18 dots
        'cmccmmcckccbbsk.................',  # 04 17 dots
        'smmcsmmcskbbbbsk................',  # 05 16 dots (x=0..15 100% opaque!)
        'kkkkkkkkkksssssbk...............',  # 06 15 dots
        'icciinjyYMkccmmbbk..............',  # 07 14 dots -> moss creeping down right hip seam
        'cmccmcgjyykbbbbbbbk.............',  # 08 13 dots
        'smsbsmsgjgkbssssssbk............',  # 09 12 dots
        'kkkkkkkkkkkkeeeeeeee............'[:21] + '.' * 11,  # 10 11 dots
        'cinccincniinkccmmbbbbk..........',  # 11 10 dots
        'ccmcttmccmmcckbbbbbbbbk.........',  # 12 09 dots
        'ssmsvvsmbsmsbkssssssssbk........',  # 13 08 dots
        'kkkkkkkkkkkkkkeeeeeeeeek........'[:25] + '.' * 7,  # 14 07 dots
        'cinyYMcincniinkccmmbbbbbbk......',  # 15 06 dots
        'ccmcjyjccmmccckbbbbbbbbbbbk.....',  # 16 05 dots
        'ssmsgjgbsmsbsmksssssssssssbk....',  # 17 04 dots
        'kkkkkkkkkkkkkkkkeeeeeeeeeeek....'[:29] + '...',  # 18 03 dots
        'nnnLLLLyYMnnLLLLnLLLLnnnnLLssk..',  # 19 02 dots -> full-width weathered stone mid-ledge + moss!
        'ssssssgjyyjssssskssssskssssssbk.',  # 20 01 dot  -> stone ledge face
        'ddddddgjjggdddddkdddddkdddddddkk',  # 21 00 dots -> damp undercut shadow (32px opaque!)
        'mccmmccmmccmmccmmccmmcckccccccnk',  # 22 straight vertical lower slate skirt + mirrored diagonal hip seam (k=23)
        'zzkkzzkkzzkkzzkkzzkkzzkksssssssk',  # 23 horizontal slate shadow (k=23)
        'mccmmccmmccmmccmmccmmccmkcccccnk',  # 24 staggered weathered charcoal-grey slate (k=24)
        'msbsmsbsmsbsmsbsmsbsmsbskssssmmk',  # 25 (k=24)
        'ssbbssbbssbbssbbssbbssbbkssssssk',  # 26 (k=24)
        'kkzzkkzzkkzzkkzzkkzzkkzzkkkkkeek',  # 27 horizontal slate shadow (k=24)
        'cmmccmmttmmccmmccmmccmmcckccccnk',  # 28 (k=25)
        'smsbsmsvvbsmsbsmsbsmsbsmsksssmmk',  # 29 (k=25)
        'bbssbbssbbssbbssbbssbbssbksssssk',  # 30 (k=25)
        'zkkzzkkzzkkzzkkzzkkzzkkzzkkkkeek',  # 31 crisp dark slate shadow row (F gate pass!, k=25)
        'cmmccmmccmmccmmccmmccmmccmkcccnk',  # 32 (k=26)
        'msbsmsbsmsbsmsbsmsbsmsbsmsksmmmk',  # 33 (k=26)
        'ssbbyYMbbssbbssbbMYybbssbbkssssk',  # 34 lush emerald moss clusters on aged lower slate (k=26)
        'kkzgyYYjkkzzkkzzjYYygkkzzkkkkeek',  # 35 (k=26)
        'cmmgjjyycmmccmmcgjjyycmmccmkccnk',  # 36 (k=27)
        'smsbgggjbsmsbsmsggggjbsmsbsksmmk',  # 37 (k=27)
        'bssbbssbbssbbssbbssbbssbbssksssk',  # 38 (k=27)
        'kzzkkzzkkzzkkzzkkzzkkzzkkzzkkeek',  # 39 horizontal slate shadow (k=27)
        'ccmmccmmccmmccyYMccmmccmmccmkcnk',  # 40 overgrown eave moss mat (k=28)
        'smsyYMbsmsbsmsjyYYjsmsbsmsbsksmk',  # 41 (k=28)
        'ssbyYYjbbssbbssgjjyyjbbssbbssksk',  # 42 (k=28)
        'kdgjyyjkddkkddkdggjjgkddkkddkeek',  # 43 damp mossy eave shadow (k=28)
        'ddggjjgkdddddddddddggkdddddddddk',  # 44 deep damp eave drip shadow
        'nnLLyjgLLnnLLLLnnLLyYMLLnnLLLssde'[:32],  # 45 weathered grey temple cornice + draping moss
        'ssssjgkgsssssksssssgjyjssskssssde'[:32],  # 46 shaded stone fascia
        'kkkkddggddkkkkddkkkkddggddkkkkdd',  # 47 100% opaque damp stone soffit matching wall.ruin.mossy!
    )

    rows = [la + ma + ra for la, ma, ra in zip(l_rows, m_rows, r_rows)]
    return _render_rows(rows, leg, (80, 48))


# =============================================================================
# Exported NOBLE_ITEMS & NOBLE_BUILDERS Registries (All 6 Items)
# =============================================================================
_NOBLE_EXTRA_RAMPS = ['marble', 'stucco', 'stone', 'iron', 'roof', 'shutter', 'cobble', 'ivy', 'wood']

NOBLE_ITEMS = {
    'wall.noble.marble': _wall_schema(
        'wall.noble.marble',
        '귀족 대리석·금장 궁전벽 2층 (Calm Carrara Marble & Gilt Colonnade)',
        '차분한 백색·아이보리 카라라 대리석 사각 패널(l/r)과 금박 코린트식 주두 플루팅 필라스터(y=2..6), 절제된 아이보리 대리석 클래식 니치·2px 금박 포인트(m), 버건디 벨벳 커튼·연철 줄리엣 발코니 프렌치 궁전창(w), 금장 아치 마호가니 쌍여닫이 대문(d).',
        [
            'l·m·w·d·r 전 조각 80×32 100% 불투명이며 바깥 경계까지 빈틈이 없다',
            'l·r 모서리 칸은 노란 로제트 없이 차분한 카라라 대리석 사각 패널과 은은한 결로 여백미를 살린다',
            'm 칸은 저대비 아이보리 대리석 클래식 니치와 2px 금박 포인트로 정제되어 있다',
            'w 칸에 아치형 프렌치 창·버건디 커튼·연철 줄리엣 발코니가 선명하다',
        ],
        _NOBLE_EXTRA_RAMPS,
    ),
    'wall.noble.marble.ground': _wall_schema(
        'wall.noble.marble.ground',
        '귀족 대리석·금장 궁전벽 1층 (Ground-Floor Carrara Marble Salon & Portal)',
        '1층 올-마블 궁전·별채용 카라라 대리석 벽(80×32). 2층 wall.noble.marble 과 동일한 차분한 카라라 패널·금박 필라스터를 유지하되, w 칸은 공중에 뜨는 2층용 줄리엣 발코니 코벨 브래킷 없이 다듬은 석조 기단 창대 위에 반듯하게 안착한 1층 장신 아치 프렌치 살롱창이며, d 칸은 백대리석 계단과 금장 아치 마호가니 대문이다.',
        [
            'l·m·w·d·r 전 조각 80×32 100% 불투명이며 2층 wall.noble.marble 및 band.noble.balustrade 와 수직 열이 완벽히 일치한다',
            'w 칸 하단에 2층용 캔틸레버 코벨 브래킷이 없으며 프렌치 살롱창이 석조 기단 창대 위에 반듯하게 앉는다',
            'd 칸에 금장 아치 마호가니 쌍여닫이 정문과 백대리석 계단이 선명하다',
        ],
        _NOBLE_EXTRA_RAMPS,
    ),
    'wall.noble.rustic': _wall_schema(
        'wall.noble.rustic',
        '귀족 러스티케이션 석조 1층 (Palazzo Rusticated Limestone Base)',
        '르네상스 팔라초풍 깊은 V홈 러스티케이션 석회암 기단층(80×32). 장단 교차 모서리 귀틀돌(l/r), 5단 베벨 마름돌과 상단 스트링코스 몰딩(m), 쐐기돌 아치 연철 방범창 응접실 창(w), 황금 벽등 한 쌍과 부채살 채광창이 달린 아치형 마차 정문(d).',
        [
            'l·m·w·d·r 전 조각 80×32 100% 불투명이며 wall.noble.marble 아래 1층 기단으로 완벽히 호환된다',
            '깊게 파인 수평·수직 러스티케이션 줄눈과 밝은 석회암 베벨 입체감이 또렷하다',
            'd 칸에 대리석 쐐기돌 아치·연철 부채살 트랜섬·쌍 황동 벽등(#f7e59c/#c97a33)이 선명하다',
        ],
        _NOBLE_EXTRA_RAMPS,
    ),
    'band.noble.balustrade': {
        'id': 'band.noble.balustrade',
        'wave': 'band',
        'kind': 'set',
        'title': '귀족 금장 발코니·난간 층띠 (Gilded Marble Balustrade Cornice)',
        'size': [3, 1],
        'layer': 'lower',
        'walk': 'X 막힘',
        'brief': '1층(wall.noble.rustic / wall.noble.marble.ground)과 2층(wall.noble.marble) 사이를 가르는 궁전 발코니·난간 층띠(48×16, 100% 불투명). 상단 금장·백대리석 코니스 선반(y=0..4), 어두운 음영 위 조각 백대리석 발루스터 난간과 모서리 받침대(y=5..11), 하단 돌출 덴틸 브래킷·처마 그림자(y=12..15).',
        'accept': [
            'l·m·r 전 조각 48×16 100% 불투명이며 상하 필라스터·귀틀돌 열과 정확히 정렬된다',
            '백대리석 발루스터 기둥과 금장 코니스 띠가 1배율에서도 귀족 궁전 난간으로 읽힌다',
        ],
        'extraRamps': list(_NOBLE_EXTRA_RAMPS),
        'pieces': [
            {'id': 'l', 'role': 'l', 'title': '왼끝', 'at': [0, 0], 'size': [1, 1], 'kind': 'band'},
            {'id': 'm', 'role': 'm', 'title': '가운데(반복)', 'at': [1, 0], 'size': [1, 1], 'kind': 'band', 'tileable': 'x'},
            {'id': 'r', 'role': 'r', 'title': '오른끝', 'at': [2, 0], 'size': [1, 1], 'kind': 'band'},
        ],
        'joins': [
            ['l', 'm', 'x'],
            ['m', 'm', 'x'],
            ['m', 'r', 'x'],
        ],
    },
    'roof.noble.mansard_iron': {
        'id': 'roof.noble.mansard_iron',
        'wave': 'roof',
        'kind': 'set',
        'title': '파리지앵 청흑철 금장 망사드 지붕 (Charcoal-Slate & Gold Parisian Mansard Roof)',
        'size': [5, 3],
        'layer': 'upper',
        'walk': '★ 사람 뒤로 지나감(그림이 사람 위)',
        'brief': '베르사유·오스만 양식 직선 45° 모임·망사드 지붕(80×48, l 32×48 · m 16×48 · r 32×48, end=2, qTopRow=False). 직선 45° 상부 사선 베벨(y=0..21)과 양끝 45° 모서리까지 끊김 없이 이어지는 전폭 금장 망사드 난간(y=19..20), 수직으로 반듯한 하부 수평 슬레이트 스커트(y=22..47) 및 l·m·r 동일 기준선(y=25..39, 10×15px)으로 정렬된 아치형 백대리석 루카른 지붕창.',
        'accept': [
            '직선 45° 상단 사선 베벨과 용마루 비율 >= 0.45(5칸 0.475 · 6칸 0.563)로 볼록한 종 모양 없이 반듯하다',
            '금장 망사드 커브 레일(#f7e59c/#c97a33)이 좌우 45° 모임 모서리 끝까지 끊김 없이 이어진다',
            'l·m·r 의 아치형 백대리석 루카른 지붕창(10×15px)이 동일한 높이와 하단선(y=39)으로 일렬 정렬된다',
        ],
        'extraRamps': list(_NOBLE_EXTRA_RAMPS),
        'pieces': [
            {'id': 'l', 'role': 'l', 'title': '왼끝(모임 사선)', 'at': [0, 0], 'size': [2, 3], 'kind': 'roof', 'qMin': 0.6, 'qTopRow': False},
            {'id': 'm', 'role': 'm', 'title': '가운데(반복)', 'at': [2, 0], 'size': [1, 3], 'kind': 'roof', 'tileable': 'x'},
            {'id': 'r', 'role': 'r', 'title': '오른끝(모임 사선)', 'at': [3, 0], 'size': [2, 3], 'kind': 'roof', 'qMin': 0.6, 'qTopRow': False},
        ],
        'joins': [
            ['l', 'm', 'x'],
            ['m', 'm', 'x'],
            ['m', 'r', 'x'],
            ['l', 'r', 'x'],
        ],
        'end': 2,
    },
    'roof.ruin.mossy_hip': {
        'id': 'roof.ruin.mossy_hip',
        'wave': 'roof',
        'kind': 'set',
        'title': '고대 이끼 석조 신전 슬레이트 지붕 (Weathered Mossy Ancient Temple Slate Roof)',
        'size': [5, 3],
        'layer': 'upper',
        'walk': '★ 사람 뒤로 지나감(그림이 사람 위)',
        'brief': '고대 이끼 석조 신전(#15)·이끼 낀 고성 대저택(#16) 전용 풍화 암회색 석판·슬레이트 모임지붕(80×48, l 32×48 · m 16×48 · r 32×48, end=2, qTopRow=False). 금박 장식과 백색 파리지앵 지붕창을 완전히 배제하고, 금 간 고대 석조 용마루와 에메랄드 이끼 군락(#264d2c..#a8ca5c), 풍화된 암회색 슬레이트 단과 이끼 덮인 석조 처마로 wall.ruin.mossy 와 100% 조화된다.',
        'accept': [
            '24k 금박 크레스팅과 순백 파리지앵 지붕창이 전혀 없으며 고대 석조·슬레이트·에메랄드 이끼로만 구성된다',
            '직선 45° 사선 실루엣과 용마루 비율 >= 0.45(5칸 0.475 · 6칸 0.563)를 충족한다',
            '처마와 용마루의 자연스러운 이끼·덩굴 군락이 wall.ruin.mossy 와 이질감 없이 이어진다',
        ],
        'extraRamps': list(_NOBLE_EXTRA_RAMPS),
        'pieces': [
            {'id': 'l', 'role': 'l', 'title': '왼끝(모임 사선)', 'at': [0, 0], 'size': [2, 3], 'kind': 'roof', 'qMin': 0.6, 'qTopRow': False},
            {'id': 'm', 'role': 'm', 'title': '가운데(반복)', 'at': [2, 0], 'size': [1, 3], 'kind': 'roof', 'tileable': 'x'},
            {'id': 'r', 'role': 'r', 'title': '오른끝(모임 사선)', 'at': [3, 0], 'size': [2, 3], 'kind': 'roof', 'qMin': 0.6, 'qTopRow': False},
        ],
        'joins': [
            ['l', 'm', 'x'],
            ['m', 'm', 'x'],
            ['m', 'r', 'x'],
            ['l', 'r', 'x'],
        ],
        'end': 2,
    },
}

NOBLE_BUILDERS = {
    'wall.noble.marble': cand_wall_noble_marble,
    'wall.noble.marble.ground': cand_wall_noble_marble_ground,
    'wall.noble.rustic': cand_wall_noble_rustic,
    'band.noble.balustrade': cand_band_noble_balustrade,
    'roof.noble.mansard_iron': cand_roof_noble_mansard_iron,
    'roof.ruin.mossy_hip': cand_roof_ruin_mossy_hip,
}

CANDIDATES = {item_id: {'A': fn} for item_id, fn in NOBLE_BUILDERS.items()}
