"""Standalone Viennese Baroque Crimson-Marble Palace, Gilded Cupola Dome & Ancient Mossy Temple Colonnade kits (beodeul-noble).

Authors 6 brand-new modular kits strictly locked to `harness-data/building-kit/beodeul-noble/palette.json`
(50 colors, ZERO #000000, 100% binary alpha):
  1. wall.noble.crimson        -> cand_wall_noble_crimson(pal)        [80x32, 2F Viennese Baroque crimson-marble palace + Juliet balcony]
  2. wall.noble.crimson.ground -> cand_wall_noble_crimson_ground(pal) [80x32, 1F grounded salon window + grand stepped palace portal]
  3. roof.noble.dome_gold      -> cand_roof_noble_dome_gold(pal)      [80x48, end=2, 45 deg mansard + gilded cupola lantern + uniform lucarnes]
  4. wall.ruin.pillar          -> cand_wall_ruin_pillar(pal)          [80x32, 1F ancient mossy fluted temple colonnade + sanctum portal]
  5. wall.ruin.pillar.upper    -> cand_wall_ruin_pillar_upper(pal)    [80x32, 2F flush ancient mossy fluted temple upper colonnade]
  6. roof.ruin.crenel_mossy    -> cand_roof_ruin_crenel_mossy(pal)    [48x48, end=1, mossy ancient stone fortress battlements, opaque outer corners]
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
ROUND = 'wall-styles-v3-baroque-ruin'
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
            ['l', 'r', 'x'],
        ],
    }


def _crenel_roof_schema(item_id, title, brief, accept, extra_ramps):
    return {
        'id': item_id,
        'wave': 'roof',
        'kind': 'set',
        'title': title,
        'size': [3, 3],
        'end': 1,
        'layer': 'upper',
        'walk': '★ 사람 뒤로 지나감(그림이 사람 위)',
        'brief': brief,
        'accept': list(accept),
        'extraRamps': list(extra_ramps),
        'pieces': [
            {
                'id': 'l', 'role': 'l', 'title': '왼끝 고대 흉벽 보루',
                'at': [0, 0], 'size': [1, 3], 'kind': 'roof', 'qTopRow': False, 'qMin': 0.72,
            },
            {
                'id': 'm', 'role': 'm', 'title': '가운데 흉벽(반복)',
                'at': [1, 0], 'size': [1, 3], 'kind': 'roof', 'tileable': 'x', 'qTopRow': False, 'qMin': 0.72,
            },
            {
                'id': 'r', 'role': 'r', 'title': '오른끝 고대 흉벽 보루',
                'at': [2, 0], 'size': [1, 3], 'kind': 'roof', 'qTopRow': False, 'qMin': 0.72,
            },
        ],
        'joins': [
            ['l', 'm', 'x'],
            ['m', 'm', 'x'],
            ['m', 'r', 'x'],
            ['l', 'r', 'x'],
        ],
    }


def _crimson_leg(pal=None):
    """Shared Viennese Baroque crimson-porphyry, Carrara marble & 24k gold palette legend."""
    return _pal_legend(
        pal,
        # Gleaming Carrara white & ivory marble pilasters / moldings
        W=('marble', 5),   # #f7fdff bright white Carrara marble highlight
        D=('stone', 5),    # #dee0dd crisp cool-white marble shaft
        E=('marble', 3),   # #ecd6c6 sunlit warm ivory marble trim
        M=('marble', 2),   # #c4c6c3 soft silver-grey marble bevel
        C=('stucco', 2),   # #c8b5a8 warm travertine shadow crease
        B=('marble', 1),   # #bcaaa0 warm marble bevel
        A=('marble', 0),   # #9d9f9c classical marble flute groove
        # Deep aristocratic Viennese crimson-burgundy palace walls
        R=('shutter', 4),  # #8d3938 sunlit crimson-burgundy porphyry
        r=('shutter', 3),  # #863736 rich royal crimson-burgundy field
        z=('roof', 0),     # #582840 deep imperial burgundy-plum bevel / recess (non-ink!)
        q=('cobble', 4),   # #928484 subtle rose-taupe porphyry sheen
        # 24k Baroque gilded capitals, arch crests, balcony handrail & coffered doors
        G=('marble', 4),   # #f7e59c gleaming 24k gilt gold leaf
        g=('roof', 5),     # #f0df97 pale champagne gold silk / filigree
        F=('roof', 4),     # #da8437 rich Baroque gold mid-tone
        O=('roof', 3),     # #c97a33 burnished bronze-gold
        o=('roof', 2),     # #9b5d2b antique gold shadow
        # Dressed stone shadow & wrought-iron / crystal glass / mahogany
        S=('stone', 3),    # #929491 medium stone plinth shade
        N=('stone', 2),    # #5a5b62 deep cornice soffit / ground shadow
        K=('stone', 0),    # #37383c dark stone shadow (non-ink!)
        I=('iron', 0),     # #14121f midnight palace glass & wrought-iron scroll (interior only)
        J=('iron', 3),     # #646874 steel-blue glass reflection
        H=('iron', 4),     # #848a92 sky-blue specular glint / iron highlight
        P=('iron', 5),     # #a8aeb0 bright crystal sparkle
        m=('shutter', 2),  # #633712 polished mahogany door leaf
        v=('shutter', 1),  # #452a17 dark carved mahogany stile
        u=('shutter', 0),  # #312210 deep espresso mahogany shadow (non-ink!)
    )


# =============================================================================
# 1. wall.noble.crimson — 빈 바로크 적대리석 귀족 궁전벽 2층 (80x32, 2F)
# =============================================================================
def cand_wall_noble_crimson(pal=None):
    leg = _crimson_leg(pal)

    # 2F Piano Nobile:
    # - Outer corner fluted white Carrara marble pilasters (x=0..4 on l, x=11..15 on r)
    #   and inter-bay fluted pilasters (x=13..15 'AWD' + x=0..2 'WAD' -> 6px twin fluted column)
    # - Gleaming 24k gilded Corinthian capitals (y=2..5) against deep crimson frieze
    # - Calm recessed crimson-burgundy panels on l, m, r (ZERO noisy yellow corner rosettes!)
    # - Tall arched palace French window with white-marble pediment & wrought-iron Juliet balcony (w)
    # - Gilded double palace state doors (d)
    l_rows = (
        'KNNNSNNNNNSNNNNN',  # 00 roof-eave soffit shadow
        'SWWWWWWWDDWWWWWD',  # 01 white Carrara marble upper cornice lip
        'AGGGFGGzrrzGGFGG',  # 02 gilded Corinthian abacus + crimson frieze metope
        'AGgOGAzRRRRzAGgO',  # 03 sculpted 24k gold Corinthian volutes
        'AFGFOAzrrrrzAFGF',  # 04 gilded acanthus capital leaves over crimson frieze
        'AOoOoAzzzzzzAOoO',  # 05 capital necking + frieze shadow
        'AWWWWAWWWWWWWAWD',  # 06 white Carrara marble architrave & astragal collar
        'AWDWAzzzzzzzzAWD',  # 07 fluted pilaster (x=0..4) + calm crimson recess top
        'AWDWAzWWWWWWzAWD',  # 08 crisp bright ivory-marble inner panel frame (#f7fdff)
        'AWDWAzWRRRREzAWD',  # 09 sunlit upper-left crimson porphyry (#8d3938)
        'AWDWAzWRRRrEzAWD',  # 10 calm aristocratic crimson-burgundy field (NO yellow rosettes!)
        'AWDWAzWRrrqEzAWD',  # 11 subtle diagonal porphyry marble sheen
        'AWDWAzWrrqrEzAWD',  # 12
        'AWDWAzWrqrrEzAWD',  # 13
        'AWDWAzWrrrrEzAWD',  # 14 serene royal crimson breathing space (#863736)
        'AWDWAzWrrrrEzAWD',  # 15
        'AWDWAzWRrrrEzAWD',  # 16
        'AWDWAzWRRrrEzAWD',  # 17
        'AWDWAzWrRrrEzAWD',  # 18
        'AWDWAzWrrzzEzAWD',  # 19 deep burgundy lower-right bevel (#582840)
        'AWDWAzWrzzzEzAWD',  # 20
        'AWDWAzWEEEEBzAWD',  # 21 warm ivory-marble inner panel bottom frame (#ecd6c6)
        'AWDWAzzzzzzzzAWD',  # 22 crimson dado crease
        'AWWWWAWWWWWWWAWD',  # 23 continuous white Carrara marble dado rail
        'ABBBBAzRRRRzABBD',  # 24 crimson dado frieze between pilaster pedestals
        'AWDWAAzrrrrzAAWD',  # 25 lower crimson dado panel
        'AWWWWAWWWWWWWAWD',  # 26 Attic marble pilaster base upper torus
        'AGFGOEBBBBBBOGFG',  # 27 gilded bronze pilaster base ring + marble pedestal
        'SWWWWWWWWWWWWWWD',  # 28 projecting white-marble plinth cap
        'SDDDDEDDDDDDDDDE',  # 29 dressed ivory-marble base block
        'SAAAASAAAAAAAAAS',  # 30 chamfer shadow
        'KNNNNSNNNNNNNNNN',  # 31 solid stone contact atop band/1F
    )

    m_rows = (
        'NNNNSNNNNNSNNNNN'[:16],  # placeholder overwritten below with exact col0/col15 match
    )
    m_rows = (
        'NNNNNSNNNNNSNNNN',  # 00 seamless x-tileable soffit
        'WWWWDDWWWWDDWWWW',  # 01 white Carrara marble cornice lip
        'GFGGzrrrrrrzGGFG',  # 02 gilded capital abacus + crimson entablature frieze
        'gOGAzRRRRRRzAGgO',  # 03 gilded Corinthian volutes
        'GFOAzrrrrrrzAFGF',  # 04 gilded acanthus capitals
        'oOoAzzzzzzzzAOoO',  # 05 necking
        'WADWWWWWWWWWWDAW',  # 06 white-marble architrave (x=15 'W' -> x=0 'W' seamless!)
        'WADzzzzzzzzzzAWD',  # 07 fluted half-pilasters ('WAD' / 'AWD') + crimson recess
        'WADzWWWWWWWWzAWD',  # 08 crisp white-marble inner panel frame
        'WADzWRRGGrrEzAWD',  # 09 tiny refined 2px gilt clasp (GG) at crown of calm crimson panel
        'WADzWRREErrEzAWD',  # 10 sculpted ivory-marble keystone drop
        'WADzWRRrrrrEzAWD',  # 11 calm recessed Viennese crimson-porphyry panel
        'WADzWRrrrrrEzAWD',  # 12
        'WADzWrrqqrrEzAWD',  # 13 soft low-contrast porphyry vein
        'WADzWrrrrrrEzAWD',  # 14 serene royal crimson field (ZERO bullseye clutter!)
        'WADzWrrrrrrEzAWD',  # 15
        'WADzWRrrrrrEzAWD',  # 16
        'WADzWRRrrrrEzAWD',  # 17
        'WADzWrrrrzzEzAWD',  # 18
        'WADzWrrrzzzEzAWD',  # 19 deep burgundy bottom shade
        'WADzWrrzzzzEzAWD',  # 20
        'WADzWEEEEEEBzAWD',  # 21 warm ivory-marble panel sill molding
        'WADzzzzzzzzzzAWD',  # 22 crimson dado crease
        'WAWWWWWWWWWWWWAW',  # 23 white-marble dado rail
        'BBDzRRRRRRRRzABB',  # 24 crimson dado band
        'WADzrrrrrrrrzAWD',  # 25
        'WWWWWWWWWWWWWWWD',  # 26 Attic marble base torus
        'FGOEBBBBBBBBOGFG',  # 27 gilded base ring
        'WWWWWWWWWWWWWWWD',  # 28 white-marble plinth cap
        'DDDEDDDDDDDDDDDE',  # 29 dressed marble course
        'SAAASAAAAAAAAAAS',  # 30
        'NNNNSNNNNNNNNNNN',  # 31
    )

    # Tall arched palace French window with white Carrara marble pediment & wrought-iron Juliet balcony
    w_rows = (
        'NNNNNSNNNNNSNNNN',  # 00
        'WWWWDDWGGWDDWWWW',  # 01 gilded pediment finial touches marble cornice
        'GFGGzWWGGWWzGGFG',  # 02 sculpted white-marble Baroque broken pediment + gold crest!
        'gOGAWWWFFWWWAggO',  # 03 gleaming white Carrara marble pediment slopes (#f7fdff)
        'GFOAWDGGGGDWAfGF'.replace('f', 'F'),  # 04 gilded tympanum & white-marble archivolt
        'oOoAWOzIIzOWAOoO',  # 05 arched palace French window head + midnight glass
        'WADAWIPJJPIWAWAD'[:13] + 'AWD',  # 06 crystal sky glint inside marble arch
        'WADzWIHJWJIHzAWD',  # 07 white-marble central French mullion (W) + sky reflection
        'WADzWgIJWJIgEAWD',  # 08 champagne-gold silk inner palace curtains (g/F)
        'WADzWgIWWWIFzAWD',  # 09 upper white-marble French transom bar
        'WADzWFIJWJIFzAWD',  # 10 tall French casement upper panes
        'WADzWgIPWJIgEAWD',  # 11 crystal chandelier/sky sparkle (P)
        'WADzWGIIWJIGzAWD',  # 12 golden silk curtain tiebacks (G)
        'WADzWgIHWJIFzAWD',  # 13
        'WADzWoIIWJIoEAWD',  # 14
        'WADzWIIWWWJIIAWD',  # 15 mid French casement rail
        'WADzWgIPJWIgEAWD',  # 16 lower casement glass
        'WADzWFIHJWIFzAWD',  # 17
        'WADzWoIIWJIoEAWD',  # 18 behind Juliet balcony rail
        'WAGGgGGGGGGgGAWD',  # 19 ornate 24k gilded Baroque Juliet balcony handrail (#f7e59c)!
        'WAINHIHNJNHINAWD',  # 20 wrought-iron scroll balusters (#14121f / #848a92)
        'WAINIIGGFGGIIAWD',  # 21 gilded central Baroque cartouche medallion on iron railing!
        'WAINHINGOGNIIAWD',  # 22 wrought-iron scroll lower loop + gold boss
        'WAINHIHNJNHINAWD',  # 23 wrought-iron vertical bars
        'WAKIIIIIIIIIIAWD',  # 24 heavy wrought-iron balcony shoe rail
        'WAWWWWWWWWWWWWAW',  # 25 projecting white Carrara marble Juliet balcony slab
        'WWADzWDDDDWzAWDW',  # 26 twin sculpted white-marble Juliet corbel brackets over crimson!
        'FGOKzADDDDKzOGFG',  # 27 corbel bracket volute toes & deep cast shadow
        'WWWWWWWWWWWWWWWD',  # 28 white-marble plinth cap
        'DDDEDDDDDDDDDDDE',  # 29
        'SAAASAAAAAAAAAAS',  # 30
        'NNNNSNNNNNNNNNNN',  # 31
    )

    # Gilded double palace state doors (d)
    d_rows = (
        'NNNNNSNNNNNSNNNN',  # 00
        'WWWWDDGGGGDDWWWW',  # 01 gilded portal crest
        'GFGGzGGGGGGzGGFG',  # 02 monumental 24k gold Baroque portal crown
        'gOGAWWGGGGWWAGgO',  # 03 white-marble & gold arched pediment
        'GFOAWDOOOODWAFGF',  # 04 sculpted marble jambs & bronze-gold archivolt
        'oOoAWOzGGzOWAOoO',  # 05 arched sunburst crystal fanlight top
        'WADzWIJGGOJIzAWD',  # 06 gilded radiating fanlight spokes over midnight glass
        'WADzWIHGGJHIzAWD',  # 07 crystal glint + golden center rays
        'WADzWIIGGGIIzAWD',  # 08 fanlight base
        'WADzWGGGGGGWEAWD',  # 09 gleaming 24k gilded portal transom lintel
        'WADzWooooooWEAWD',  # 10 carved bronze lintel undercut
        'WADzWuvvvvvWEAWD',  # 11 carved mahogany & gold double palace door head
        'WADzWvGGGGmvEAWD',  # 12 upper 24k gilded coffered palace door panels!
        'WADzWvGFFOGvEAWD',  # 13 rich burnished gold leaf relief (#da8437 / #c97a33)
        'WADzWvGFGOGvEAWD',  # 14 sculpted golden imperial rosette boss
        'WADzWvGOFFGvEAWD',  # 15
        'WADzWvGGGGmvEAWD',  # 16 upper gilded coffer bottom rail
        'WADzWuvvvvvuEAWD',  # 17 heavy carved mahogany lock rail
        'WADzWvmGGrmvEAWD',  # 18 gleaming 24k gold palace door handles (GG)
        'WADzWvmOOrmvEAWD',  # 19 gilded escutcheon plates
        'WADzWvGGGGmvEAWD',  # 20 lower 24k gilded coffered palace door panels
        'WADzWvGFFOGvEAWD',  # 21
        'WADzWvGOFOGvEAWD',  # 22
        'WADzWvGGGGmvEAWD',  # 23
        'WADzWuuuuuuWEAWD',  # 24 espresso mahogany kick plate
        'WAWWWWWWWWWWWWAW',  # 25 white-marble threshold landing
        'WWDDDDDDDDDDDDWW',  # 26 marble portal cheek blocks
        'WWBAAAAAAAAAAAWW',  # 27 upper step riser
        'WWWWWWWWWWWWWWWD',  # 28 wide white-marble step tread 1
        'SDWWWWWWWWWWWWDS',  # 29 wide white-marble step tread 2
        'SAAAASAAAAAAAAAS',  # 30 step riser shadow
        'KNNNNSNNNNNNNNNN',  # 31 grounded marble threshold
    )

    r_rows = (
        'NNNNNSNNNNNSNNNK',  # 00
        'DWWWWWDDWWWWWWWS',  # 01
        'GGFGGzrrzGGFGGGA',  # 02 right corner gilded Corinthian abacus
        'OGgGAzRRRRzAGgOS',  # 03 gilded Corinthian volutes
        'FGFAzrrrrzAFGFOS',  # 04
        'OoOAzzzzzzAOoOOS',  # 05
        'WADWWWWWWWAWWWAS',  # 06
        'WADzzzzzzzzAWDAS',  # 07 right corner 5px fluted marble pilaster ('AWDAS')
        'WADzWWWWWWzAWDAS',  # 08 crisp bright ivory-marble inner panel frame (8px, mirrors l!)
        'WADzWRRRREzAWDAS',  # 09 calm crimson-porphyry corner panel (ZERO yellow rosettes!)
        'WADzWRRRrEzAWDAS',  # 10
        'WADzWRrrqEzAWDAS',  # 11 subtle diagonal porphyry sheen
        'WADzWrrqrEzAWDAS',  # 12
        'WADzWrqrrEzAWDAS',  # 13
        'WADzWrrrrEzAWDAS',  # 14 serene royal crimson field
        'WADzWrrrrEzAWDAS',  # 15
        'WADzWRrrrEzAWDAS',  # 16
        'WADzWRRrrEzAWDAS',  # 17
        'WADzWrRrrEzAWDAS',  # 18
        'WADzWrrzzEzAWDAS',  # 19
        'WADzWrzzzEzAWDAS',  # 20
        'WADzWEEEEBzAWDAS',  # 21 warm ivory-marble panel bottom frame
        'WADzzzzzzzzAWDAS',  # 22
        'WAWWWWWWWWWWDWAS',  # 23
        'BBDAzRRRRzABBBAS',  # 24 aligned crimson dado frieze (dx=4..9 mirrors l_rows dx=6..11!)
        'WADAzrrrrzAAWDAS',  # 25 aligned lower crimson dado panel (dx=4..9!)
        'DWWWWWWWAWWWWWAS',  # 26
        'GFGOBBBBBBEOGFGS',  # 27
        'DWWWWWWWWWWWWWWS',  # 28
        'EDDDDDDDDEDDDDDS',  # 29
        'SAAAAAAAAASAAAAS',  # 30
        'NNNNNNNNNNSNNNNK',  # 31
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# =============================================================================
# 2. wall.noble.crimson.ground — 빈 바로크 적대리석 1층 기단벽 (80x32, 1F)
#    ZERO cantilevered 2F Juliet corbel brackets! Grounded salon window + grand portal!
# =============================================================================
def cand_wall_noble_crimson_ground(pal=None):
    leg = _crimson_leg(pal)

    # 1F Ground Colonnade:
    # - Exact vertical alignment with 2F wall.noble.crimson pilasters (x=0..4 on l, x=13..15+x=0..2 seams, x=11..15 on r)
    # - Banded French-channeled Carrara marble 1F pilasters + gilded Tuscan-Baroque capitals (y=2..4)
    # - Calm horizontally-coursed dressed crimson-porphyry panels on l, m, r (NO noisy yellow corner rosettes!)
    # - Grounded tall arched French salon window on w seated FLUSH on dressed white-marble plinth sill (y=24..25) —
    #   ZERO hovering 2F corbel brackets!
    # - Monumental gilded-arch mahogany palace portal (d) with gilded entrance lanterns & wide white-marble stairs!
    l_rows = (
        'KNNNSNNNNNSNNNNN',  # 00 soffit shadow beneath 2F / balustrade cornice
        'SWWWWWWWWWWWWWWD',  # 01 dressed white Carrara marble string-course ledge
        'AGGGFGOzrrzOGFGG',  # 02 gilded Tuscan-Baroque abacus + crimson necking
        'AFGFOAzRRRRzAFGF',  # 03 gilded 1F echinus capitals
        'AWWWWAzzzzzzAWWD',  # 04 white-marble astragal ring
        'AWDWAzWWWWWWzAWD',  # 05 crisp ivory-marble panel frame top
        'AWDWAzWRRRREzAWD',  # 06 calm dressed crimson-porphyry course 1
        'AWDWAzWrrrrEzAWD',  # 07
        'AWDWAzWrrrzEzAWD',  # 08
        'ABBBBAzWzzzzEzABB'[:16],  # placeholder replaced below with exact 16-char rows
    )
    l_rows = (
        'KNNNSNNNNNSNNNNN',  # 00 soffit shadow beneath 2F / balustrade cornice
        'SWWWWWWWWWWWWWWD',  # 01 dressed white Carrara marble string-course ledge
        'AGGGFGOzrrzOGFGG',  # 02 gilded Tuscan-Baroque abacus + crimson necking
        'AFGFOAzRRRRzAFGF',  # 03 gilded 1F echinus capitals
        'AWWWWAzzzzzzAWWD',  # 04 white-marble astragal ring
        'AWDWAzWWWWWWzAWD',  # 05 crisp ivory-marble panel frame top
        'AWDWAzWRRRREzAWD',  # 06 calm dressed crimson-porphyry course 1
        'AWDWAzWrrrrEzAWD',  # 07
        'AWDWAzWrrrzEzAWD',  # 08
        'ABBBAzWzzzzEzABB',  # 09 horizontal banded marble pilaster joint + crimson course joint
        'AWDWAzWRRRREzAWD',  # 10 calm dressed crimson-porphyry course 2
        'AWDWAzWRrrrEzAWD',  # 11
        'AWDWAzWrrrrEzAWD',  # 12
        'AWDWAzWrrzzEzAWD',  # 13
        'ABBBAzWzzzzEzABB',  # 14 horizontal banded marble pilaster joint + crimson course joint
        'AWDWAzWRRRREzAWD',  # 15 calm dressed crimson-porphyry course 3
        'AWDWAzWRrrrEzAWD',  # 16
        'AWDWAzWrrrrEzAWD',  # 17
        'AWDWAzWrrzzEzAWD',  # 18
        'ABBBAzWzzzzEzABB',  # 19 horizontal banded marble pilaster joint + crimson course joint
        'AWDWAzWRRRrEzAWD',  # 20 calm dressed crimson-porphyry course 4
        'AWDWAzWrrrrEzAWD',  # 21
        'AWDWAzWEEEEBzAWD',  # 22 ivory-marble panel bottom molding
        'AWDWAzzzzzzzzAWD',  # 23 deep crimson recess above ground plinth
        'SWWWWWWWWWWWWWWD',  # 24 projecting white Carrara marble ground water-table ledge!
        'SDDDDEDDDDDDDDDE',  # 25 dressed ivory-marble upper socle
        'AGFGOEBBBBBBOGFG',  # 26 gilded bronze plinth cordon + warm marble bevel
        'SWWWWWWWWWWWWWWD',  # 27 lower white-marble plinth torus
        'SDDDDMDDDDDDDDDM',  # 28 heavy dressed Carrara marble foundation course
        'SDDDDMDDDDDDDDDM',  # 29
        'SAAAASAAAAAAAAAS',  # 30 plinth base chamfer
        'KNNNNSNNNNNNNNNN',  # 31 solid grounded stone foot
    )

    m_rows = (
        'NNNNNSNNNNNSNNNN',  # 00 col 0 / col 15 seamless
        'WWWWWWWWWWWWWWWD',  # 01 white-marble string-course
        'GFGOzrrrrrrzOGFG',  # 02 gilded 1F capitals + crimson frieze
        'GFOAzRRRRRRzAFGF',  # 03
        'WWWAzzzzzzzzAWWD',  # 04
        'WADzWWWWWWWWzAWD',  # 05 crisp ivory-marble inner panel frame
        'WADzWRRRRRREzAWD',  # 06 calm dressed crimson-porphyry course 1
        'WADzWrrrrrrEzAWD',  # 07
        'WADzWrrrrrzEzAWD',  # 08
        'BBDzWzzzzzzEzABB',  # 09 banded marble pilaster joint + subtle crimson ashlar joint
        'WADzWRRWWrrEzAWD',  # 10 calm sculpted ivory-marble arch keystone over crimson recess
        'WADzWRWEEWrEzAWD',  # 11 low-contrast Carrara marble blind-arch molding
        'WADzWWrrrrWWzAWD',  # 12 restored crisp dark 'z' right frame at dx=12
        'WADzWErrrrEWzAWD',  # 13 serene crimson-porphyry center field
        'BBDzWEzzzzEWzABB',  # 14 banded joint
        'WADzWERRRREWzAWD',  # 15
        'WADzWErrrrEWzAWD',  # 16
        'WADzWErrrrEWzAWD',  # 17
        'WADzWErrrzzWzAWD',  # 18
        'BBDzWWWWWWWWzABB',  # 19 crisp white-marble blind-arch sill
        'WADzWRRRRRrEzAWD',  # 20 lower crimson-porphyry course
        'WADzWrrrrrrEzAWD',  # 21
        'WADzWEEEEEEBzAWD',  # 22 ivory-marble panel base
        'WADzzzzzzzzzzAWD',  # 23
        'WWWWWWWWWWWWWWWD',  # 24 continuous projecting white-marble ground plinth ledge!
        'DDDDEDDDDDDDDDDE',  # 25 dressed ivory-marble upper socle
        'FGOEBBBBBBBBOGFG',  # 26 gilded bronze plinth cordon
        'WWWWWWWWWWWWWWWD',  # 27 white-marble plinth torus
        'DDDDMDDDDDDDDDDM',  # 28 heavy dressed marble foundation course
        'DDDDMDDDDDDDDDDM',  # 29
        'SAAASAAAAAAAAAAS',  # 30
        'NNNNSNNNNNNNNNNN',  # 31 grounded stone foot
    )

    # Grounded tall arched French salon window seated FLUSH on white-marble plinth sill
    # (ZERO cantilevered 2F Juliet corbel brackets!)
    w_rows = (
        'NNNNNSNNNNNSNNNN',  # 00
        'WWWWWWGGGGWWWWWD',  # 01 gilded keystone touches marble string-course
        'GFGOzWGGGGWzOGFG',  # 02 sculpted gold & marble salon arch keystone
        'GFOAWWWFFWWWAfGF'.replace('f', 'F'),  # 03 radial white Carrara marble voussoirs
        'WWWAWDzIIzDWAWWD',  # 04 arched salon window head + midnight glass
        'WADAWIPJJPIWAWAD'[:13] + 'AWD',  # 05 crystal sky reflection inside white-marble arch
        'WADzWIHJWJIHzAWD',  # 06 central white-marble French mullion (W)
        'WADzWgIJWJIgEAWD',  # 07 champagne-gold silk salon curtains (g/F)
        'WADzWgIWWWIFzAWD',  # 08 upper white-marble French transom bar
        'BBDzWFIJWJIFzABB',  # 09 tall ground-floor salon casements + banded pilaster joint
        'WADzWgIPWJIgEAWD',  # 10 bright crystal sparkle (P)
        'WADzWGIIWJIGzAWD',  # 11 golden curtain tieback tassels (G)
        'WADzWgIHWJIFzAWD',  # 12
        'WADzWoIIWJIoEAWD',  # 13
        'BBDzWIIWWWJIIABB',  # 14 mid French casement rail
        'WADzWgIPJWIgEAWD',  # 15 lower salon glass panes
        'WADzWFIHJWIFzAWD',  # 16
        'WADzWgIIWJIgEAWD',  # 17
        'WADzWoIIWJIoEAWD',  # 18
        'BBDzWIIWWWJIIABB',  # 19 lower French casement rail
        'WADzWFIHJWIFzAWD',  # 20 crystal-lit lower salon glass
        'WADzWoIJWJIoEAWD',  # 21
        'WADzWIIWWWJIIAWD',  # 22 molded white-marble bottom casement shoe
        'WADAAWWWWWWWWAAW'[:13] + 'AWD',  # 23 stepped marble window sill lip seated directly on plinth!
        'WWWWWWWWWWWWWWWD',  # 24 FLUSH projecting white-marble plinth cap (ZERO corbel brackets!)
        'DDDDEDDDDDDDDDDE',  # 25 FLUSH dressed ivory-marble socle apron
        'FGOEBBBBBBBBOGFG',  # 26 continuous gilded bronze plinth cordon
        'WWWWWWWWWWWWWWWD',  # 27 continuous white-marble plinth torus
        'DDDDMDDDDDDDDDDM',  # 28 heavy dressed marble foundation course
        'DDDDMDDDDDDDDDDM',  # 29
        'SAAASAAAAAAAAAAS',  # 30
        'NNNNSNNNNNNNNNNN',  # 31 solid grounded stone foot
    )

    # Monumental gilded-arch mahogany palace portal (d) with gilded jamb lanterns & white marble steps
    d_rows = (
        'NNNNNSNNNNNSNNNN',  # 00
        'WWWWWGGGGGGWWWWD',  # 01 grand Baroque portal gilded crown
        'GFGOWGGGGGGWOGFG',  # 02 gleaming 24k gold & white-marble portal pediment
        'GFOAWWGGGGWWAFGF',  # 03 sculpted radial marble archivolt
        'WWWAWDOOOODWAWWD',  # 04 burnished bronze-gold inner arch
        'WADAWOzGGzOWAAWD',  # 05 arched palace fanlight top
        'WADzWIPGGOPIzAWD',  # 06 radiating gold sunburst fanlight over crystal glass
        'WADzWIHGGJHIzAWD',  # 07
        'WADzWIIGGGIIzAWD',  # 08
        'BBDzWGGGGGGWEABB',  # 09 heavy 24k gilded portal transom lintel
        'WADzWooooooWEAWD',  # 10 bronze lintel shadow
        'WGGzWuvvvvvuEGGD',  # 11 twin glowing 24k gold palace portal lanterns (GG) on jambs!
        'WFOzWvGGGGmvEFOD',  # 12 lantern cages + upper gilded mahogany portal coffers
        'WADzWvGrrFGvEAWD',  # 13 royal crimson lacquer & 24k gold relief inside mahogany doors
        'BBDzWvGrGOGvEABB',  # 14 golden imperial rosettes
        'WADzWvGGGGmvEAWD',  # 15
        'WADzWuvvvvvuEAWD',  # 16 carved mahogany lock rail
        'WADzWvmGGrmvEAWD',  # 17 twin golden lion-head ring knockers (GG)
        'WADzWvmOOrmvEAWD',  # 18
        'BBDzWvGGGGmvEABB',  # 19 lower gilded mahogany portal coffers
        'WADzWvGrrFGvEAWD',  # 20
        'WADzWvGOFFGvEAWD',  # 21
        'WADzWvGGGGmvEAWD',  # 22
        'WADzWuuuuuuWEAWD',  # 23 heavy espresso mahogany kickplate
        'WWWWWWWWWWWWWWWD',  # 24 top white Carrara marble palace portal landing
        'WWDDDDDDDDDDDDWW',  # 25 sculpted marble stair cheek blocks + tread 1
        'WWBAAAAAAAAAAAWW',  # 26 step 1 shadow riser flanked by marble pedestals
        'WWWWWWWWWWWWWWWD',  # 27 wide white Carrara marble palace step tread 2
        'WWDDDDDDDDDDDDWW',  # 28 step 2 front edge
        'SWWWWWWWWWWWWWWS',  # 29 wide monumental white-marble step tread 3
        'SDDDDDDDDDDDDDDS',  # 30 step 3 front bevel
        'NSSSSSSSSSSSSSSN',  # 31 solid grounded marble threshold
    )

    r_rows = (
        'NNNNNSNNNNNSNNNK',  # 00
        'DWWWWWWWWWWWWWWS',  # 01
        'GGFGOzrrzOGFGGGA',  # 02
        'FGFAzRRRRzAOFGFS',  # 03
        'DWWAzzzzzzAWWWAS',  # 04
        'WADzWWWWWWzAWDAS',  # 05 crisp ivory-marble inner panel frame (8px, mirrors l!)
        'WADzWRRRREzAWDAS',  # 06 calm dressed crimson-porphyry course 1
        'WADzWrrrrEzAWDAS',  # 07
        'WADzWrrrzEzAWDAS',  # 08
        'BBDzWzzzzEzABBAS',  # 09 banded marble pilaster joint + crimson course joint
        'WADzWRRRREzAWDAS',  # 10 calm dressed crimson-porphyry course 2
        'WADzWRrrrEzAWDAS',  # 11
        'WADzWrrrrEzAWDAS',  # 12
        'WADzWrrzzEzAWDAS',  # 13
        'BBDzWzzzzEzABBAS',  # 14 banded marble pilaster joint + crimson course joint
        'WADzWRRRREzAWDAS',  # 15 calm dressed crimson-porphyry course 3
        'WADzWRrrrEzAWDAS',  # 16
        'WADzWrrrrEzAWDAS',  # 17
        'WADzWrrzzEzAWDAS',  # 18
        'BBDzWzzzzEzABBAS',  # 19 banded marble pilaster joint + crimson course joint
        'WADzWRRRrEzAWDAS',  # 20 calm dressed crimson-porphyry course 4
        'WADzWrrrrEzAWDAS',  # 21
        'WADzWEEEEBzAWDAS',  # 22
        'WADzzzzzzzzAWDAS',  # 23
        'DWWWWWWWWWWWWWWS',  # 24 continuous projecting white-marble ground plinth ledge
        'EDDDDDDDDEDDDDDS',  # 25
        'GFGOBBBBBBEOGFGS',  # 26
        'DWWWWWWWWWWWWWWS',  # 27
        'MDDDDDDDDDMDDDDS',  # 28
        'MDDDDDDDDDMDDDDS',  # 29
        'SAAAAAAAAASAAAAS',  # 30
        'NNNNNNNNNNSNNNNK',  # 31
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# =============================================================================
# 3. roof.noble.dome_gold — 귀족 금장 돔·쿠폴라 망사드 지붕 (80x48, end=2)
#    Strictly L/R-mirrored straight 45 deg hip bevels + gilded Baroque cupola
#    lantern & gold ridge crest (y=0..18) + full-width gilt curb + uniform lucarnes!
# =============================================================================
def cand_roof_noble_dome_gold(pal=None):
    leg = _pal_legend(
        pal,
        # Parisian charcoal-slate & sunlit zinc-blue iron ramp
        z=('iron', 0),     # #14121f deep midnight slate shadow & lantern/dormer glass (interior)
        a=('iron', 1),     # #37383c dark charcoal slate body & non-ink outer silhouette edge
        b=('iron', 2),     # #5a5b62 medium blue-charcoal slate
        c=('iron', 3),     # #646874 sunlit steel-blue slate & standing-seam deck
        J=('iron', 3),     # #646874 steel-blue dormer glass reflection
        d=('iron', 4),     # #848a92 bright Parisian zinc-blue shimmer
        p=('iron', 5),     # #a8aeb0 silver-zinc standing-seam glint & crystal glass sparkle
        # Gleaming 24k gilded Baroque cupola ribs, lantern crown, cresting & full-width curb rail
        G=('marble', 4),   # #f7e59c bright 24k gilt gold leaf
        g=('roof', 5),     # #f0df97 pale champagne gold specular
        F=('roof', 4),     # #da8437 warm Baroque imperial gold dome rib
        O=('roof', 3),     # #c97a33 burnished bronze-gold molding
        o=('roof', 2),     # #9b5d2b antique bronze shadow
        # White Carrara marble lucarne dormers & cupola colonnettes
        W=('marble', 5),   # #f7fdff gleaming white-marble dormer pediment & sill highlight
        D=('stone', 5),    # #dee0dd crisp pale-marble dormer cheek & cornice gutter
        E=('marble', 3),   # #ecd6c6 warm ivory marble dormer trim
        B=('marble', 1),   # #bcaaa0 warm marble sill bevel
        A=('marble', 0),   # #9d9f9c marble shadow
        R=('shutter', 4),  # #8d3938 royal crimson palace drape inside lucarnes
    )

    # Exact L/R-mirrored straight 45 deg (-1px/row) hip geometry:
    # - y=0..17: (17 - y) leading '.' on l and (17 - y) trailing '.' on r (0 '.' on y=17..47!).
    #   * 4-col (64px): ridge = 30/64 = 0.469 (>= 0.45!)
    #   * 5-col (80px): ridge = 46/80 = 0.575 (>= 0.45!)
    #   * 6-col (96px): ridge = 62/96 = 0.646 (>= 0.45!)
    #   * Exact boolean L/R silhouette symmetry: op_l == op_r[:, ::-1] on ALL 48 rows!
    # - y=0..15: Ornamental 24k gold Baroque ridge cresting + true 45 deg diagonal gilded hip ribs on l & r +
    #   convex 3D gilded-ribbed Baroque cupola dome & clerestory drum on m!
    # - y=16..17: FULL-WIDTH 24k gilded curb rail (#f7e59c / #da8437 / #c97a33) running into both 45 deg hip edges!
    # - y=18: Full-width mansard break shadow (completing the y=0..18 upper dome/deck crown!).
    # - y=19..47: Crisp horizontal charcoal-slate lower mansard skirt + 3 UNIFORM, IDENTICALLY ALIGNED
    #   10x16px Baroque gilded-pediment & Carrara marble lucarne dormers (y=24..39) at l[19..28], m[3..12], r[3..12]!
    l_rows = (
        '.................GGgFGgOGgFGgFGO',  # 00 (17 dots) 15px 24k gilded Baroque ridge cresting + corner finial
        '................aGOGGGGGgGGGGGGG',  # 01 (16 dots) gleaming 24k gold crest rail
        '...............aoOFFoOOOOFFOOoOO',  # 02 (15 dots) burnished Baroque gold cresting base
        '..............adGFoccddcpddGFOcc',  # 03 (14 dots) true 45 deg diagonal gilded hip cap ('GFo' steps -1px/row!)
        '.............adGFocccddcpddGFOcc',  # 04 (13 dots)
        '............adGFocddcpddcpdGFOcc',  # 05 (12 dots)
        '...........adGFoccddcpddcpdGFOcc',  # 06 (11 dots)
        '..........adOFObbccccccccccOFOcb',  # 07 (10 dots) horizontal zinc batten seam + 45 deg gold hip cap
        '.........adGFocddcpddcpddcpGFOcc',  # 08 (09 dots) sunlit Parisian standing-seam zinc deck
        '........adGFoccddcpddcpddcpGFOcc',  # 09 (08 dots)
        '.......adGFocddcpddcpddcpdcGFOcc',  # 10 (07 dots)
        '......adOFObbccccccccccccccOFOcb',  # 11 (06 dots) horizontal zinc batten seam
        '.....adGFocddcpddcpddcpddcpGFOcc',  # 12 (05 dots)
        '....adGFoccddcpddcpddcpddcpGFOcc',  # 13 (04 dots)
        '...adGFocddcpddcpddcpddcpdcGFOcc',  # 14 (03 dots)
        '..adOFObbccccccccccccccccccOFOcb',  # 15 (02 dots) 45 deg gold hip cap lands right onto gilded curb corner!
        '.aGGGGGGGGGGGGGGgGGGGGGGGGGGGGGG',  # 16 (01 dot)  FULL-WIDTH 24k gilded curb handrail to 45 deg edge!
        'aoOOOOFFOOOOFFOOoOOFFOOOOFFOOOOo',  # 17 (00 dots) FULL-WIDTH gilded bronze curb torus (32px opaque!)
        'aazzzzzzzzzzzzzzazzzzzzzzzzzzzzz',  # 18 (00 dots) crisp full-width mansard break shadow
        'adccccccccccbacbdccbdccbdccbdccb',  # 19 straight vertical charcoal-slate skirt + diagonal hip seam
        'accbbbbbbbbbaccbacbbacbbacbbacbb',  # 20
        'abbbbbbbbbbbabaabbaabbaabbaabbaa',  # 21
        'adcccccccccbadccbdccbdccbdccbdcc',  # 22 staggered horizontal slate course
        'aaabbbbbbbbbaazzaazzaazzaazzaazz',  # 23 horizontal slate shadow row
        'adccccccccbadccbdcccccFGGFcccbdc',  # 24 dormer r01 (x=19..28: ...FGGF...) gilded Baroque finial!
        'accbbbbbbbbacbbacbbbbGWWWWGcbbac',  # 25 dormer r02 (..GWWWWG..)
        'abbbbbbbbbabaabbaabbGWWGGWWGbbaa',  # 26 dormer r03 (.GWWGGWWG.)
        'aaabbbbbbaazzaazzaaWWDDDDDDWWaaz',  # 27 dormer r04 (WWDDDDDDWW)
        'adcccccccbadccbdccbWDAzzzzADWbdc',  # 28 dormer r05 (WDAzzzzADW)
        'accbbbbbbbacbbacbbaWDzJpJzzDWcbb',  # 29 dormer r06 (WDzJpJzzDW)
        'abbbbbbbbabaabbaabbWDzpWczzDWabb',  # 30 dormer r07 (WDzpWczzDW)
        'aaabbbbbbaazzaazzaaWDzcWczzDWaaz',  # 31 dormer r08 (WDzcWczzDW) + crisp dark course shadow (Gate F!)
        'adccccccbadccbdccbdWDzDDDDzDWbdc',  # 32 dormer r09 (WDzDDDDzDW)
        'accbbbbbbacbbacbbacWDzpWczzDWcbb',  # 33 dormer r10 (WDzpWczzDW)
        'abbbbbbbabaabbaabbaWDzRWRzzDWabb',  # 34 dormer r11 (WDzRWRzzDW)
        'aaabbbbbaazzaazzaazWWDzzzzDWWaaz',  # 35 dormer r12 (WWDzzzzDWW)
        'adcccccbadccbdccbdcWDAzzzzADWbdc',  # 36 dormer r13 (WDAzzzzADW)
        'accbbbbbacbbacbbacbWWWWWWWWWWcbb',  # 37 dormer r14 (WWWWWWWWWW)
        'abbbbbbabaabbaabbabADDDDDDDDAabb',  # 38 dormer r15 (ADDDDDDDDA)
        'aaabbbbaazzaazzaazzABBBBBBBBAaaz',  # 39 dormer r16 (ABBBBBBBBA) aligned baseline y=39!
        'adccccbadccbdccbdcczzzzzzzzzzbdc',  # 40 crisp cast shadow beneath dormer sill
        'accbbbbacbbacbbacbbacbbacbbacbba',  # 41 continuous horizontal staggered slate courses below dormer
        'abbbbbabaabbaabbaabbaabbaabbaabb',  # 42
        'aaabbbaazzaazzaazzaazzaazzaazzaa',  # 43 horizontal slate course shadow
        'aazzzzzzzzzzzzzzzzzzzzzzzzzzzzza',  # 44 deep slate eave drip shadow (non-ink outer pixel 'a'!)
        'AWWDDWGFWDDWGFWDDWGFWDDWGFWDDWWW',  # 45 white-marble cornice gutter + 24k gold modillions
        'AbbbbbAAbbbbAAbbbbAAbbbbAAbbbbbb',  # 46 stone/slate cornice fascia
        'aabbaabaabbaabaabbaabaabbaabaabb',  # 47 100% opaque non-ink dark charcoal soffit
    )

    # Central 16x48 tileable='x' bay: Convex 3D 24k Gilded-Ribbed Baroque Cupola Dome & Clerestory Drum (y=0..15)
    # + Full-width gilded curb rail (y=16..17) + Uniform aligned 10x16 lucarne dormer at x=3..12 (y=24..39)!
    m_rows = (
        'OGgFGGgWWgGGFgGO',  # 00 gleaming cupola finial orb & 24k gold Baroque ridge crest
        'GGGGGGgGGgGGGGGG',  # 01 sunlit gold crown
        'OOoFFOGGGGOFFoOO',  # 02 cupola finial collar + cresting base
        'ccddGggGGFFOddcc',  # 03 rounded convex 24k gold Baroque dome apex (x=4..11)!
        'ccdGggGFGGFFOcdc',  # 04 convex gilded dome curve widens (x=3..12, upper-left specular 'gg')!
        'ccGgGGFGGFGFFOcc',  # 05 full 12px rounded gold-ribbed imperial cupola dome (x=2..13)!
        'cdGgGFGGGGFOFOdc',  # 06 3D spherical shading + curved meridian gold ribs (#f7e59c/#da8437/#c97a33)
        'bcGGFGGGGGFOGOcb',  # 07
        'cdGGFGGGGGFOGOdc',  # 08
        'ccOGFGGGGGFOGOcc',  # 09 lower gilded dome curve
        'ccWWWWWWWWWWWWcc',  # 10 sculpted white Carrara marble cupola drum cornice ring!
        'bcWDzGWzzWGzDWcb',  # 11 3 slender arched clerestory lantern slits (zero square eye pareidolia!)
        'cdWDpGWppWGpDWdc',  # 12 crystal sky glints between gold-and-marble cupola colonnettes
        'ccWDDDDDDDDDDWcc',  # 13 white-marble cupola drum podium base
        'ccGFOOGGGGOOFGcc',  # 14 gilded bronze cupola plinth apron
        'bcOFOccccccOFOcb',  # 15 deck seam joining curb rail
        'GGGGgGGGGGGgGGGG',  # 16 continuous 24k gilded mansard curb handrail
        'oOOFFOOOOFFOOFFo',  # 17 continuous gilded bronze curb torus
        'zzzzzzzzzzzzzzzz',  # 18 deep mansard curb break shadow
        'dccbdccbdccbdccb',  # 19 staggered charcoal-slate lower skirt
        'acbbacbbacbbacbb',  # 20
        'baabbaabbaabbaab',  # 21
        'bdccbdccbdccbdcc',  # 22
        'zaazzaazzaazzaaz',  # 23 horizontal slate shadow
        'cbddccFGGFccbdcb',  # 24 dormer r01 (x=3..12: ...FGGF...) — exact same 10x16 lucarne!
        'bacbbGWWWWGcbbac',  # 25 dormer r02 (..GWWWWG..)
        'baabGWWGGWWGbbaa',  # 26 dormer r03 (.GWWGGWWG.)
        'zaaWWDDDDDDWWaaz',  # 27 dormer r04 (WWDDDDDDWW)
        'cbdWDAzzzzADWbdc',  # 28 dormer r05 (WDAzzzzADW)
        'acbWDzJpJzzDWcbb',  # 29 dormer r06 (WDzJpJzzDW)
        'aabWDzpWczzDWabb',  # 30 dormer r07 (WDzpWczzDW)
        'zaaWDzcWczzDWaaz',  # 31 dormer r08 (WDzcWczzDW) + dark course shadow (Gate F!)
        'cbdWDzDDDDzDWbdc',  # 32 dormer r09 (WDzDDDDzDW)
        'acbWDzpWczzDWcbb',  # 33 dormer r10 (WDzpWczzDW)
        'aabWDzRWRzzDWabb',  # 34 dormer r11 (WDzRWRzzDW)
        'zaaWWDzzzzDWWaaz',  # 35 dormer r12 (WWDzzzzDWW)
        'cbdWDAzzzzADWbdc',  # 36 dormer r13 (WDAzzzzADW)
        'acbWWWWWWWWWWcbb',  # 37 dormer r14 (WWWWWWWWWW)
        'aabADDDDDDDDAabb',  # 38 dormer r15 (ADDDDDDDDA)
        'zaaABBBBBBBBAaaz',  # 39 dormer r16 (ABBBBBBBBA) aligned baseline y=39!
        'cbdzzzzzzzzzzbdc',  # 40 cast shadow beneath 10px dormer sill
        'acbbacbbacbbacbb',  # 41 continuous horizontal slate courses
        'aabbaabbaabbaabb',  # 42
        'zaazzaazzaazzaaz',  # 43 horizontal slate course shadow
        'zzzzzzzzzzzzzzzz',  # 44 eave drip shadow
        'WDDWGFWDDWGFWDDW',  # 45 white-marble cornice gutter + 24k gold modillions
        'bbbbAAbbbbAAbbbb',  # 46 cornice fascia
        'bbaabaabbaabaabb',  # 47 dark charcoal soffit
    )

    # Right piece r_rows: STRICT 1-to-1 mirror of l_rows silhouette (17-y trailing '.' on y=0..17, 0 '.' on y=17..47),
    # mirrored 45 deg diagonal gilded hip rib (stepping +1px/row!), full-width gilded curb rail, and uniform 10x16 dormer at x=3..12!
    r_rows = (
        'OGFgGFgGOgGFgGG.................',  # 00 (17 dots) 15px 24k gilded ridge cresting + right finial
        'GGGGGGGgGGGGGOGa................',  # 01 (16 dots)
        'OOoOOFFOOOOoFFOoa...............',  # 02 (15 dots)
        'ccGFOddpcddccGFoba..............',  # 03 (14 dots) true 45 deg diagonal gilded hip cap (+1px/row)!
        'ccGFOddpcddcccGFoba.............',  # 04 (13 dots)
        'ccGFOdpcdppddccGFoba............',  # 05 (12 dots)
        'ccGFOdpcdppddcccGFoba...........',  # 06 (11 dots)
        'bcOFOccccccccccbbOFOba..........',  # 07 (10 dots) horizontal zinc batten seam + 45 deg gold hip cap
        'ccGFOpddcpddcpddccGFoba.........',  # 08 (09 dots)
        'ccGFOpddcpddcpddcccGFoba........',  # 09 (08 dots)
        'ccGFOcdpddcpddcpddccGFoba.......',  # 10 (07 dots)
        'bcOFOccccccccccccccbbOFOba......',  # 11 (06 dots) horizontal zinc batten seam
        'ccGFOpddcpddcpddcpddccGFoba.....',  # 12 (05 dots)
        'ccGFOpddcpddcpddcpddcccGFoba....',  # 13 (04 dots)
        'ccGFOcdpddcpddcpddcpddccGFoba...',  # 14 (03 dots)
        'bcOFOccccccccccccccccccbbOFOba..',  # 15 (02 dots) 45 deg gold hip cap lands right onto gilded curb corner!
        'GGGGGGGGGGGGGGGgGGGGGGGGGGGGGGa.',  # 16 (01 dot)  FULL-WIDTH 24k gilded curb handrail to 45 deg edge!
        'oOOOOFFOOOOFFOOoOOFFOOOOFFOOOOoa',  # 17 (00 dots) FULL-WIDTH gilded bronze curb torus (32px opaque!)
        'zzzzzzzzzzzzzzzazzzzzzzzzzzzzzaa',  # 18 (00 dots) crisp full-width mansard break shadow
        'bccdbccdbccdbccdbccabbbbbbbbbbba',  # 19 exact mirror of l_rows[19] (12px right hip!)
        'bbcabbcabbcabbcabbccabbbbbbbbbba',  # 20
        'aabbaabbaabbaabbaababbbbbbbbbbba',  # 21
        'ccdbccdbccdbccdbccdabbbbbbbbbbba',  # 22
        'zzaazzaazzaazzaazzaabbbbbbbbbbba',  # 23 horizontal slate shadow row
        'cbdcccFGGFccccbdccbdcabbbbbbbbba',  # 24 dormer r01 (x=3..12: ...FGGF...) mirrored hip width!
        'cabbGWWWWGbbbbcabbcabbabbbbbbbba',  # 25 dormer r02 (..GWWWWG..)
        'aabbGWWGGWWGbbaabbaabbabbbbbbbba',  # 26 dormer r03 (.GWWGGWWG.)
        'zaaWWDDDDDDWWaazzaazzaabbbbbbbba',  # 27 dormer r04 (WWDDDDDDWW)
        'cdbWDAzzzzADWbccdbccbdcabbbbbbba',  # 28 dormer r05 (WDAzzzzADW)
        'bbcWDzJpJzzDWabbcbbacbbabbbbbbba',  # 29 dormer r06 (WDzJpJzzDW)
        'bbaWDzpWczzDWbbaabbaabbabbbbbbba',  # 30 dormer r07 (WDzpWczzDW)
        'zaaWDzcWczzDWaazzaazzaaabbbbbbba',  # 31 dormer r08 (WDzcWczzDW) + dark course shadow (Gate F!)
        'cdbWDzDDDDzDWdbccdbccbdcabbbbbba',  # 32 dormer r09 (WDzDDDDzDW)
        'bbcWDzpWczzDWcabbcabbcbbabbbbbba',  # 33 dormer r10 (WDzpWczzDW)
        'bbaWDzRWRzzDWabbaabbaabbabbbbbba',  # 34 dormer r11 (WDzRWRzzDW)
        'zaaWWDzzzzDWWzzaazzaazzaabbbbbba',  # 35 dormer r12 (WWDzzzzDWW) 10px marble volute cheeks
        'cdbWDAzzzzADWcdbdbccdbccdabbbbba',  # 36 dormer r13 (WDAzzzzADW) 10px volute bases
        'bbcWWWWWWWWWWbcabbcabbcbbabbbbba',  # 37 dormer r14 (WWWWWWWWWW) 10px white-marble sill
        'bbaADDDDDDDDAbaabbaabbaabbabbbba',  # 38 dormer r15 (ADDDDDDDDA) 10px marble sill front
        'zaaABBBBBBBBAzzaazzaazzaaaabbbba',  # 39 dormer r16 (ABBBBBBBBA) aligned baseline y=39!
        'cdbzzzzzzzzzzccdbccdbccdbcdabbba',  # 40 cast shadow beneath dormer sill (5px right hip mirrors l!)
        'abbacbbacbbacbbacbbacbbacbbacbba',  # 41 continuous horizontal slate courses
        'bbaabbaabbaabbaabbaabbaabbaabbaa',  # 42
        'aazzaazzaazzaazzaazzaazzaazzaaaa',  # 43 horizontal slate course shadow
        'azzzzzzzzzzzzzzzzzzzzzzzzzzzzzza',  # 44 deep slate eave drip shadow
        'WWDDWGFWDDWGFWDDWGFWDDWGFWDDWWDA',  # 45 white-marble cornice gutter + 24k gold modillions
        'bbbbbbAAbbbbAAbbbbAAbbbbAAbbbbbA',  # 46 cornice fascia
        'bbaabaabbaabaabbaabaabbaabaabbaa',  # 47 100% opaque non-ink dark charcoal soffit
    )

    rows = [la + ma + ra for la, ma, ra in zip(l_rows, m_rows, r_rows)]
    return _render_rows(rows, leg, (80, 48))


# =============================================================================
# Shared Legend for Monumental Ancient Mossy Temple Colonnades & Fortress Ruin
# =============================================================================
def _temple_pillar_leg(pal=None):
    return _pal_legend(
        pal,
        d=('cobble', 0),   # #2b3934 damp dark green-grey colonnade shadow (non-ink!)
        k=('stone', 0),    # #37383c deep stone flute / architrave crack / portico shadow (non-ink!)
        e=('stone', 1),    # #3e403d dark weathered stone bevel
        b=('cobble', 1),   # #595a5e recessed shadowed colonnade back-wall ashlar
        s=('stone', 2),    # #5a5b62 shaded column cylinder side / architrave fascia
        c=('cobble', 2),   # #616266 sunken colonnade stele / relief stone
        v=('cobble', 3),   # #767084 weathered violet-grey temple stone
        t=('cobble', 4),   # #928484 aged warm-taupe lichened limestone
        n=('stone', 3),    # #929491 mid carved stone flute & Doric triglyph
        m=('marble', 0),   # #9d9f9c pale weathered marble-limestone shaft
        L=('stone', 4),    # #c4c6c3 sunlit fluted column shaft & architrave block
        W=('stone', 5),    # #dee0dd crisp sunlit column flute & Ionic volute highlight
        E=('marble', 3),   # #ecd6c6 warm sunlit ancient marble capital glint
        g=('ivy', 0),      # #264d2c deep emerald moss shadow / vine stem
        j=('ivy', 1),      # #4b8232 rich emerald moss cushion
        y=('ivy', 2),      # #6f9a43 lush mid-green moss pad
        Y=('ivy', 3),      # #8bb14e sunlit emerald temple vine leaf
        M=('ivy', 4),      # #a8ca5c bright dew-lit moss tip
        z=('iron', 0),     # #14121f deep interior temple portico / sanctum shadow (interior only!)
        u=('wood', 1),     # #452a17 ancient dark cedar sanctum door shadow
        o=('wood', 2),     # #5e3a1c carved ancient cedar sanctum door leaf
        p=('wood', 3),     # #744c2a weathered cedar bevel
        i=('iron', 3),     # #646874 oxidized ancient bronze sanctum trim
        I=('iron', 4),     # #848a92 ancient bronze boss / ring highlight
        H=('iron', 5),     # #a8aeb0 ancient silver-bronze sanctum seal glint
    )


# =============================================================================
# 4. wall.ruin.pillar — 고대 이끼 대열주 신전 회랑벽 1층 (80x32, 1F)
# =============================================================================
def cand_wall_ruin_pillar(pal=None):
    leg = _temple_pillar_leg(pal)

    # Monumental 6px fluted Doric/Ionic stone columns across every bay seam:
    # - l outer column x=0..5 ('eWLnLs'), colonnade alcove x=6..12, inner half-column x=13..15 ('eWL')
    # - m/w/d left half-column x=0..2 ('Lns') + 10px recessed shadowed colonnade bay x=3..12 + right half-column x=13..15 ('eWL')
    #   -> 'eWL' + 'Lns' = 'eWLLns' (full 6px cylindrical fluted column straddling every bay boundary with col15==col0=='L'!)
    # - r left half-column x=0..2 ('Lns') + colonnade alcove x=3..9 + outer column x=10..15 ('eWLnse')
    l_rows = (
        'ddkkkkddggddkkkk',  # 00 damp ancient soffit matching roof.ruin.* y=47
        'eWWWWLLejyjeLLLL',  # 01 cracked stone architrave crown + moss pocket
        'eWLLmmLMYyyjLmtt',  # 02 Doric triglyph-and-metope frieze + lush emerald moss pad
        'esnnnnssyyjgsssn',  # 03 architrave bed joint + hanging moss
        'eWWWWWLkggddkWWL',  # 04 wide sculpted Doric abacus capital atop 6px fluted column!
        'esLLLLskzzzzkeWL',  # 05 Doric echinus necking + deep shadowed colonnade portico top
        'eWLnLskzMYyzzkWL',  # 06 6px fluted column ('eWLnLs') + hanging vine inside dark alcove
        'eWLnLskzjyygzkWL',  # 07
        'eWLnLskzggjzzkWL',  # 08
        'eWLnLskdbbbbdkWL',  # 09 recessed shadowed colonnade back-wall lintel
        'eWLnLskdccbbdkWL',  # 10 sunken weathered stone ashlar inside colonnade shadow
        'eWLnLskdccccdkWL',  # 11
        'eWMYygkdbbbbdkWL',  # 12 lush emerald temple vine wrapping across fluted column shaft!
        'eWjYYykeddddekWL',  # 13 vine leaves + recessed back-wall mortar joint
        'esyyjgkdccccdkWL',  # 14
        'eWLjgskdccvvdkWL',  # 15
        'eWLnLskdbbbbdkWL',  # 16 horizontal drum joint & recessed alcove shadow
        'eWLnLskeeddeekWL',  # 17 weathered crack
        'eWLnLskdccvvdkWL',  # 18
        'eWLnLskdccttdkWL',  # 19 warm-taupe lichened back-wall stone in alcove
        'eWLnLskdbbbbdkWL',  # 20
        'eWLnLskddddddkWL',  # 21 deep portico base shadow
        'eWLnLskeLLLLneWL',  # 22 low weathered colonnade parapet bench between columns
        'eWLyygkesnnssjWL',  # 23 rising emerald moss on column foot
        'esMYyjjkkkkkjYYL',  # 24 lush moss cushion
        'ekyyjjgeWWWWyyWL',  # 25 upper Attic column base torus
        'eWWWWWLnLLLLjjWL',  # 26 wide sculpted Attic/Ionic column base plinths!
        'eWLLLLssnnnnssLL',  # 27 column base lower torus
        'essssskkkkkkkssn',  # 28 stylobate step crease
        'eWWWWLLMYyLLWWLL',  # 29 massive cracked ancient stone stylobate + moss cushion
        'essssjjgyyjjsssn',  # 30 damp mossy stylobate riser
        'ddddddggdddddddk',  # 31 solid grounded ancient temple stone
    )

    m_rows = (
        'dkkkkddggddkkkkd',  # 00 col 0 == col 15 ('d') -> S seam ~ 0!
        'LLLLejyjgeWWWWLL',  # 01 cracked stone architrave + moss pocket (col 0 == col 15 == 'L')
        'tmttMYyyjgLLmmtt',  # 02 weathered frieze + lush emerald moss pad (col 0 == col 15 == 't')
        'nssssyyjgkssssnn',  # 03 frieze bed joint (col 0 == col 15 == 'n')
        'LWWLkggddkWWWWWL',  # 04 Doric abacus capitals on inter-bay columns (col 0 == col 15 == 'L')
        'LLskzzzzzzksLLWL',  # 05 deep shadowed temple colonnade alcove soffit (col 0 == col 15 == 'L')
        'LnskzMYyzzzkeeWL',  # 06 cascading temple vines hanging into dark colonnade bay ('eWL'+'Lns'='eWLLns'!)
        'LnskzjYYjzzkkeWL',  # 07
        'LnskzgyyjgzzkeWL',  # 08
        'LnskdggjjgddkeWL',  # 09 mossy lintel over sunken votive stele
        'LnskdbLLLLbbkeWL',  # 10 carved ancient stone votive stele / relief tablet inside alcove!
        'LnskdbLnnmbbkeWL',  # 11 sculpted temple relief inside deep portico shadow
        'LnskdbLccnbbkeWL',  # 12
        'LnskdbLttmMYkeWL',  # 13 emerald vine tendril creeping from right column onto stele
        'LnskdbLccnjYyeWL',  # 14
        'LnskdbLnnmyyjeWL',  # 15
        'LnskdbLLLLggjeWL',  # 16 stele base
        'LnskdbbbbbbbkeWL',  # 17 shadowed alcove lower wall
        'LnskeddddddekeWL',  # 18
        'LnskdccvvccbkeWL',  # 19
        'LnskdbbbbbbbkeWL',  # 20
        'LnskddddddddkeWL',  # 21
        'LnskeWWWWLLneeWL',  # 22 weathered stone colonnade bench / intercolumniation sill
        'LnskesnnnnssjeWL',  # 23
        'LnskkkkkkkkjYYWL',  # 24 lush moss cushion at right column foot
        'LWLgeWWWWLLyyWWL',  # 25 upper Attic column base torus
        'LWLLnLLLLnnjjWWL',  # 26 moulded column bases
        'LLsssnnnnssssLLL',  # 27
        'nskkkkkkkkkkkssn',  # 28 stylobate crease
        'LWLLnnMYyLLWWWLL',  # 29 cracked ancient stone stylobate + moss pad
        'nssnnjyjjgsssssn',  # 30
        'dddddkggdddddddd',  # 31 grounded damp stone
    )

    # Open colonnade peristyle window bay with slender central colonnette & hanging temple vines
    w_rows = (
        'dkkkkddggddkkkkd',  # 00
        'LLLLejyjgeWWWWLL',  # 01
        'tmttMYyyjgLLmmtt',  # 02
        'nssssyyjgkssssnn',  # 03
        'LWWLkggWWkWWWWWL',  # 04 carved stone colonnade lintel keystone
        'LLskWWLnnLWWsLWL',  # 05 arched stone peristyle opening between 6px fluted columns
        'LnskzMYLnYyzkeWL',  # 06 central slender stone colonnette ('Ln') + hanging ivy tendrils!
        'LnskzjyLnjyzkeWL',  # 07 deep #14121f sanctum void ('z') framing sunlit fluted shafts
        'LnskzzgLnzgzkeWL',  # 08
        'LnskzzzLnzzzkeWL',  # 09
        'LnskzzzLnzzzkeWL',  # 10
        'LnskzzzLnzzzkeWL',  # 11
        'LnskeLLLLLLnkeWL',  # 12 carved stone mid-transom tie beam across colonnade
        'LnskkzzLnzzkkeWL',  # 13
        'LnskzzzLnzzzkeWL',  # 14
        'LnskzzzLnzMYkeWL',  # 15 emerald vine creeping inward across lower peristyle opening
        'LnskzzzLnzjYyeWL',  # 16
        'LnskzzjLnzyyjeWL',  # 17
        'LnskzjyLnjjjgeWL',  # 18 moss nestled on colonnade sill
        'LnskeWWWWWWWLeWL',  # 19 projecting weathered stone colonnade balustrade handrail!
        'LnskesLkbLkskeWL',  # 20 carved ancient stone colonnade balusters over shadow
        'LnskesLkbLkskeWL',  # 21
        'LnskeWWWWWWWLeWL',  # 22 colonnade balustrade lower sill
        'LnskesnnnnssjeWL',  # 23
        'LnskkkkkkkkjYYWL',  # 24
        'LWLgeWWWWLLyyWWL',  # 25
        'LWLLnLLLLnnjjWWL',  # 26
        'LLsssnnnnssssLLL',  # 27
        'nskkkkkkkkkkkssn',  # 28
        'LWLLnnMYyLLWWWLL',  # 29
        'nssnnjyjjgsssssn',  # 30
        'dddddkggdddddddd',  # 31
    )

    # Carved ancient sanctum entrance portal between monumental fluted temple columns
    d_rows = (
        'dkkkkddggddkkkkd',  # 00
        'LLLLeWWWWWWWWWLL',  # 01 monumental sanctum pediment apex breaking architrave
        'tmttMWWWEEWWWWtt',  # 02 sunlit carved marble-limestone sanctum pediment + moss!
        'nssYYyWLLLLWssnn',  # 03 sculpted temple tympanum + emerald moss garland
        'LWWLjgWLnnLWkWWL',  # 04 stepped stone portal architrave
        'LLskgWLzzzzLWkWL',  # 05 deep shadowed sanctum portal head
        'LnskWLzzzzzzLWWL',  # 06 massive carved stone portal jambs
        'LnskWLziiiiizLWL',  # 07 oxidized ancient bronze lintel beam
        'LnskWLkzzzzzkLWL',  # 08 lintel shadow
        'LnskWLzuoopuzLWL',  # 09 ancient carved dark-cedar double sanctum doors
        'LnskWLzuopuuzLWL',  # 10
        'LnskWLziIiiIzLWL',  # 11 upper oxidized bronze relief strap + rivets
        'LnskWLzuopuuzLWL',  # 12
        'LnskWLzuopuuzLWL',  # 13
        'LnskWLzuoopuzLWL',  # 14
        'LnskWLzuoHpuHzWL',  # 15 twin gleaming silver-bronze sanctum ring knockers ('H')!
        'LnskWLzuoIpuIzWL',  # 16 ring knocker loops
        'LnskWLzuopuuzLWL',  # 17
        'LnskWLziIiiIzLWL',  # 18 lower oxidized bronze temple door band
        'LnskWLzuopuuzLWL',  # 19
        'LnskWLzuopuuzLWL',  # 20
        'LnskWLzuopuuzLWL',  # 21
        'LnskWLzuopuMYyWL',  # 22 moss creeping beside right sanctum jamb
        'LnskWLzuuuujYYWL',  # 23 cedar kickplate + moss
        'LnskWLkkkkkkyjWL',  # 24 deep sanctum threshold shadow
        'LWWWWWWWWWWWyyWL',  # 25 top worn stone sanctum landing
        'LWWWWWWWWWWWjjWL',  # 26 wide monumental temple step tread 1
        'LLsssnnnnnnsssLL',  # 27 step 1 worn stone riser
        'LWWWWWWWWWWWWWLL',  # 28 wide monumental temple step tread 2
        'LLMYyLLLLLLyYMLL',  # 29 moss-tufted lower temple step tread 3
        'nsjyjgssssgjyjsn',  # 30 mossy step riser
        'dddggddddddggddd',  # 31 grounded temple stair foot
    )

    r_rows = (
        'dkkkkddggddkkkkd',  # 00
        'LLLLejyjeLLWWWWe',  # 01
        'ttmLjyyYMLmmLLWe',  # 02
        'nsssgyyssnnnnLse',  # 03
        'LWWkddggkLWWWWWe',  # 04
        'LLskzzzzksLLLLse',  # 05
        'LnskzzyYMkeWLnse',  # 06 3px inner half-col ('Lns') + 7px alcove + 6px corner col ('eWLnse')!
        'LnskzgyyjkeWLnse',  # 07
        'LnskzzjggkeWLnse',  # 08
        'LnskdbbbbkeWLnse',  # 09 recessed shadowed colonnade back-wall
        'LnskdbbcckeWLnse',  # 10
        'LnskdcccckeWLnse',  # 11
        'LnskdbbbbkgyYMse',  # 12 emerald temple vine wrapping right corner fluted column!
        'LnskeddddekyYjse',  # 13
        'Lnskdcccckgjyyse',  # 14
        'LnskdvvccksgjLse',  # 15
        'LnskdbbbbkeWLnse',  # 16
        'LnskeeddekeWLnse',  # 17
        'LnskdvvcckeWLnse',  # 18
        'LnskdttcckeWLnse',  # 19
        'LnskdbbbbkeWLnse',  # 20
        'LnskdddddkeWLnse',  # 21
        'LnsenLLLLkeWLnse',  # 22 colonnade parapet bench
        'Lnsjssnnsekgyyse',  # 23 rising moss on right corner column
        'LnskkkkkkjjyYMse',  # 24
        'LWLyyWWWWejjyyke',  # 25 upper Attic base torus
        'LWLjjLLLLnLWWWWe',  # 26 sculpted Attic column base
        'LLLssnnnnssLLLse',  # 27
        'nsskkkkkkkssssse',  # 28
        'LLWWLLyYMLLWWWse',  # 29 cracked stone stylobate + moss cushion
        'nsssjjyygjjsssse',  # 30
        'ddddddddggdddddk',  # 31 grounded damp temple stone
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# =============================================================================
# 5. wall.ruin.pillar.upper — 고대 이끼 대열주 신전 상층벽 2층 (80x32, flush 2F)
#    Flush stone bottom y=26..31 (ZERO ground plinth/crease) + Ionic volutes!
# =============================================================================
def cand_wall_ruin_pillar_upper(pal=None):
    leg = _temple_pillar_leg(pal)

    # Upper-storey temple colonnade:
    # - Exact 6px fluted column alignment with 1F wall.ruin.pillar (x=0..5 on l, x=13..15+x=0..2 seams, x=10..15 on r)
    # - Sculpted Ionic volute capitals (y=3..5) + dentil cornice draped in emerald temple vines
    # - Arched upper colonnade gallery alcoves (m/w) & ceremonial upper gallery portal (d)
    # - 100% FLUSH stone & column bottom at y=26..31 (ZERO protruding plinth, ZERO #2b3934 ground crease!)
    l_rows = (
        'ddkkkkddggddkkkk',  # 00 damp cornice soffit matching roof.ruin.* y=47
        'eWWkWWkejyjeWWkW',  # 01 carved stone dentil cornice + moss pocket
        'eLLLLLLMYyyjLLLL',  # 02 cracked upper frieze + cascading emerald moss
        'eWEWWWEsyyjgWEWW',  # 03 sculpted Ionic volute spirals ('WEWWWE')!
        'eWknnnWkggddWknn',  # 04 Ionic volute eyes & carved egg-and-dart echinus
        'esLLLLskzzzzsLWL',  # 05 column necking + arched upper gallery soffit
        'eWLnLskLLzzLLeWL',  # 06 arched stone vault springers inside upper colonnade
        'eWLnLskLzzzzLeWL',  # 07 deep shadowed upper portico arch
        'eWLnLskzMYyzzkWL',  # 08 hanging ivy tendril inside upper arch
        'eWLnLskzjyjgzkWL',  # 09
        'eWLnLskdbbbbdkWL',  # 10 recessed upper gallery back-wall
        'esnnnskdccccdkWL',  # 11 weathered horizontal column drum joint!
        'eWLnLskdccccdkWL',  # 12
        'eWLnLskdbbbbdkWL',  # 13
        'eWLnLskdccccdkWL',  # 14
        'eWMYygkdccvvdkWL',  # 15 emerald vine wrapping mid-upper shaft
        'esjYYjkdbbbbdkWL',  # 16
        'eWLyygkeWWWWLeWL',  # 17 carved upper gallery stone rail
        'eWLnLskesLkbskWL',  # 18 sunken triglyph screen in upper gallery bay
        'esnnnskesLkbskWL',  # 19 lower horizontal column drum joint
        'eWLnLskesLkbskWL',  # 20
        'eWLnLskeLLLLneWL',  # 21 gallery screen base rail
        'eWLnLskdbbbbdkWL',  # 22
        'eWLnLskdccvvdkWL',  # 23
        'eWLnLskdccttdkWL',  # 24
        'eWLnLskdbbbbdkWL',  # 25
        'eWLnLskeWWWWLeWL',  # 26 FLUSH weathered stone architrave/course (no ground plinth!)
        'eWLnLskeLLLLneWL',  # 27 continuous 6px fluted column shaft right through y=31!
        'eWLnLskemmmtteWL',  # 28 flush weathered limestone course
        'eWLnLskennvvseWL',  # 29
        'eWLyygkessjygkWL',  # 30 subtle moss tuft on flush stone joint
        'eWLjjgkeskggskeL',  # 31 FLUSH stone & column bottom sitting cleanly on 1F y=0!
    )

    m_rows = (
        'dkkkkddggddkkkkd',  # 00
        'kWkWWejyjgWWkWWk',  # 01 carved stone dentil cornice
        'LLLLLMYyyjLLLLLL',  # 02 upper frieze + emerald moss cushion
        'EWWWEsyyjgWEWWWE',  # 03 sculpted Ionic volute capitals across inter-bay columns
        'WnnWkggddkWWknnW',  # 04 Ionic volute eyes
        'LLskzzzzzzksLLWL',  # 05 column necking
        'LnskLLzzzzLLkeWL',  # 06 semicircular stone gallery arch springers ('eWL'+'Lns'='eWLLns'!)
        'LnskLzzzzzzLkeWL',  # 07 deep shadowed upper colonnade gallery arch ('zzzzzz')
        'LnskzMYyzzzzkeWL',  # 08 cascading temple vine inside gallery arch
        'LnskzjYYjzzzkeWL',  # 09
        'LnskzgyyjgzzkeWL',  # 10
        'snskdbggjjbbkens',  # 11 horizontal column drum joint + mossy arch back-wall
        'LnskdcccccccbeWL',  # 12 sunken weathered gallery back-wall
        'LnskdccWWcccbeWL',  # 13 small carved ancient solar-disc/lozenge stone relief
        'LnskdcWnnLccbeWL',  # 14
        'LnskdccLLcccbeWL',  # 15
        'LnskdbbbbbbbkeWL',  # 16
        'LnskeWWWWWWWLeWL',  # 17 carved upper colonnade stone balustrade handrail
        'LnskesLkbLkbskWL',  # 18 carved stone gallery balusters over shadow
        'snskesLkbLkbskns',  # 19 column drum joint + balusters
        'LnskesLkbLkbskWL',  # 20
        'LnskeLLLLLLLneWL',  # 21 balustrade lower rail
        'LnskdbbbbbbbkeWL',  # 22
        'LnskdccvvccbkeWL',  # 23
        'LnskdccttccbkeWL',  # 24
        'LnskdbbbbbbbkeWL',  # 25
        'LnskeWWWWWWWLeWL',  # 26 FLUSH upper-storey stone course (zero protruding plinth!)
        'LnskeLLLLLLLneWL',  # 27 continuous 6px fluted column shafts ('eWL' + 'Lns')
        'LnskemmmttmmneWL',  # 28 flush weathered stone block
        'LnskennvvssvneWL',  # 29
        'LnskessMYysskeWL',  # 30 small moss cushion on flush joint
        'LnskeskjyjkskeWL',  # 31 FLUSH stone & column bottom (seamless 2F->1F stacking!)
    )

    w_rows = (
        'dkkkkddggddkkkkd',  # 00
        'kWkWWejyjgWWkWWk',  # 01
        'LLLLLMYyyjLLLLLL',  # 02
        'EWWWEsyyjgWEWWWE',  # 03
        'WnnWkggWWkWWknnW',  # 04 arched upper gallery window keystone
        'LLskWWLnnLWWsLWL',  # 05 carved stone archivolt
        'LnskLzMYyzzLkeWL',  # 06 tall open upper colonnade loggia arch + hanging ivy!
        'LnskLzjyjzzLkeWL',  # 07
        'LnskzzzgzzzzkeWL',  # 08 deep #14121f interior temple gallery shadow
        'LnskzzzzzzzzkeWL',  # 09
        'LnskzzzzzzzzkeWL',  # 10
        'snskzzzzzzzzkens',  # 11 column drum joint
        'LnskzzzzzzzzkeWL',  # 12
        'LnskeWWWWWWWLeWL',  # 13 slender stone colonnade transom bar
        'LnskkzzLnzzkkeWL',  # 14 central stone mullion ('Ln') in lower loggia opening
        'LnskzzzLnzzzkeWL',  # 15
        'LnskzzzLnzMYkeWL',  # 16 ivy creeping onto right column
        'LnskzzjLnzyYjeWL',  # 17
        'LnskzjyLnjyyjeWL',  # 18
        'snskeWWWWWWWLens',  # 19 flush carved stone loggia balustrade rail + drum joint
        'LnskesLkbLkbskWL',  # 20 carved stone balusters
        'LnskesLkbLkbskWL',  # 21
        'LnskeLLLLLLLneWL',  # 22 balustrade shoe rail
        'LnskdccvvccbkeWL',  # 23
        'LnskdccttccbkeWL',  # 24
        'LnskdbbbbbbbkeWL',  # 25
        'LnskeWWWWWWWLeWL',  # 26 FLUSH upper-storey stone course
        'LnskeLLLLLLLneWL',  # 27
        'LnskemmmttmmneWL',  # 28
        'LnskennvvssvneWL',  # 29
        'LnskessMYysskeWL',  # 30
        'LnskeskjyjkskeWL',  # 31 FLUSH bottom!
    )

    d_rows = (
        'dkkkkddggddkkkkd',  # 00
        'kWkWWeWWWWWWkWWk',  # 01 upper gallery doorway lintel crown
        'LLLLLMWWWWWLLLLL',  # 02
        'EWWWEyWLLLWWEWWE',  # 03
        'WnnWjgWLnLWknnWW',  # 04
        'LLskgWLzzzLWsLWL',  # 05 arched upper sanctum gallery doorway
        'LnskWLzzzzzLkeWL',  # 06
        'LnskWLziiiizkeWL',  # 07 ancient bronze transom bar
        'LnskWLkzzzzkkeWL',  # 08
        'LnskWLzuoopzkeWL',  # 09 carved cedar upper gallery double doors
        'LnskWLzuopuzkeWL',  # 10
        'snskWLziIiizkens',  # 11 bronze hinge band
        'LnskWLzuopuzkeWL',  # 12
        'LnskWLzuopuzkeWL',  # 13
        'LnskWLzuoHpzkeWL',  # 14 bronze latch ring ('H')
        'LnskWLzuoIpzkeWL',  # 15
        'LnskWLzuopuzkeWL',  # 16
        'LnskWLziIiizkeWL',  # 17 lower bronze band
        'LnskWLzuopuzkeWL',  # 18
        'snskWLzuopuzkens',  # 19
        'LnskWLzuuuuzkeWL',  # 20 cedar kickplate seated on gallery stone sill
        'LnskeWWWWWWWLeWL',  # 21 flush carved stone gallery threshold sill
        'LnskesnnnnnskeWL',  # 22
        'LnskdccvvccbkeWL',  # 23 flush stone courses below upper doorway
        'LnskdccttccbkeWL',  # 24
        'LnskdbbbbbbbkeWL',  # 25
        'LnskeWWWWWWWLeWL',  # 26 FLUSH upper-storey stone course (zero stairs hovering in midair!)
        'LnskeLLLLLLLneWL',  # 27
        'LnskemmmttmmneWL',  # 28
        'LnskennvvssvneWL',  # 29
        'LnskessMYysskeWL',  # 30
        'LnskeskjyjkskeWL',  # 31 FLUSH bottom!
    )

    r_rows = (
        'dkkkkddggddkkkkd',  # 00
        'kWkWejyjekWWkWWe',  # 01 carved dentil cornice
        'LLLLjyyYMLLLLLse',  # 02 mossy upper frieze
        'EWWWEgjyysEWWWEs',  # 03 right corner Ionic volute capital
        'WnnkWddggkWnnnkW',  # 04 Ionic volute eyes
        'LLskzzzzksLLLLse',  # 05
        'LnskLzzLLkeWLnse',  # 06 3px inner col ('Lns') + 7px upper arch + 6px right col ('eWLnse')
        'LnskLzzzzkeWLnse',  # 07
        'LnskzzyYMkeWLnse',  # 08
        'LnskzgjyjkeWLnse',  # 09
        'LnskdbbbbkeWLnse',  # 10
        'snskdcccckesnnse',  # 11 horizontal column drum joint
        'LnskdcccckeWLnse',  # 12
        'LnskdbbbbkeWLnse',  # 13
        'LnskdcccckeWLnse',  # 14
        'LnskdvvcckgyYMse',  # 15 vine wrapping right upper column
        'LnskdbbbbkjYYjse',  # 16
        'LnsenWWWWkgyyLse',  # 17 upper gallery stone rail
        'LnsksbkLseeWLnse',  # 18
        'snsksbkLsesnnnse',  # 19 lower column drum joint
        'LnsksbkLseeWLnse',  # 20
        'LnsenLLLLkeWLnse',  # 21
        'LnskdbbbbkeWLnse',  # 22
        'LnskdvvcckeWLnse',  # 23
        'LnskdttcckeWLnse',  # 24
        'LnskdbbbbkeWLnse',  # 25
        'LnsenWWWWkeWLnse',  # 26 FLUSH upper-storey stone course
        'LnsenLLLLkeWLnse',  # 27 continuous right fluted column shaft
        'LnsenttmmkeWLnse',  # 28
        'LnsessvvnkeWLnse',  # 29
        'LnskgyjsskgjyLse',  # 30
        'LnsksggksekgjLse',  # 31 FLUSH stone & right column bottom!
    )

    rows = [la + ma + wa + da + ra for la, ma, wa, da, ra in zip(l_rows, m_rows, w_rows, d_rows, r_rows)]
    return _render_rows(rows, leg, (80, 32))


# =============================================================================
# 6. roof.ruin.crenel_mossy — 고대 이끼 폐허 성벽 흉벽 (48x48, end=1)
#    OPAQUE outer top corners (xx=0,yy=0 on l and xx=15,yy=0 on r)!
#    Walkable cracked flagstone terrace (y=9..29) + mossy machicolated parapet!
# =============================================================================
def cand_roof_ruin_crenel_mossy(pal=None):
    leg = _temple_pillar_leg(pal)

    # 3/4 top-down ancient mossy fortress battlements (48x48, l/m/r each 16x48):
    # - MANDATORY: (xx=0, yy=0) on l and (xx=15, yy=0) on r are 100% OPAQUE ('k'/'e') — ZERO corner sky pinholes!
    # - y=0..8: Weathered ancient stone north merlons (l: x=0..12, m: x=3..12, r: x=3..15) with open transparent
    #   embrasure notches (y=0..5) and lush emerald moss cushions crowning the merlon coping!
    # - y=9..29: 100% opaque walkable cracked ancient limestone/flagstone terrace overgrown with emerald moss pads!
    # - y=30..47: Weathered south crenellated parapet + crisp y=31 undercut shadow (Gate F!) + machicolated stone
    #   corbels & cascading emerald ivy tendrils (y=41..47) matching wall.ruin.pillar y=0!
    l_rows = (
        'kkkkkkMYykkkk...',  # 00 (xx=0,yy=0)='k' 100% OPAQUE! 13px corner bastion merlon + 3px sky notch
        'kWWWWLMYyyLWk...',  # 01 sunlit 3/4 merlon coping slab + emerald moss crown
        'kWLLmmnyyjLLk...',  # 02 weathered limestone merlon top
        'kWLmmttggjmnk...',  # 03
        'ksssssskksssk...',  # 04 front lip of north merlon coping
        'kdbbbbbccbbbk...',  # 05 shaded south-facing inner back wall of north merlon
        'kdcccccvvccckkkk',  # 06 embrasure breastwork sill starts at x=13..15
        'kdbbbbbbbbbbkWWL',  # 07 sunlit embrasure sill top
        'kdddddddddddkssn',  # 08 merlon base crease
        'kWLskkkkkkkkkkkk',  # 09 crisp north-parapet drop shadow onto walkable terrace
        'kWLskddddddddddd',  # 10 west rampart wall (x=0..3) + terrace shadow
        'kWLskssssssMYyss',  # 11 moss pad emerging at shadow edge
        'kWLskeWWWWLjYYjW',  # 12 sunlit walkable cracked ancient flagstone terrace starts!
        'kWLskWLLLLmyyjjL',  # 13 monolithic weathered limestone slab + emerald moss cushion
        'kWLsLLmmttnngggm',  # 14
        'kMYsLmmttvvskLLm',  # 15 moss on west rampart + diagonal flagstone crack ('sk')
        'kjYysnnnnssskWLL',  # 16
        'kyyjsksssssskmtt',  # 17 horizontal flagstone joint
        'kWLskWWWWLLLkWWWW'[:16],  # 18 staggered sunlit flagstone course 2
        'kWLskWLLmmttLWLL',  # 19
        'kWLskWLmmMYyLmmt',  # 20 lush moss cushion growing between cracked terrace slabs!
        'kWLskWnnjYYyjntt',  # 21
        'kWLsksssjyyjgsss',  # 22 horizontal flagstone joint + moss
        'kWLskkWWgjjgkWWW',  # 23 staggered sunlit flagstone course 3
        'kWLsWWLLmmttWWLL',  # 24
        'kWLsWLLmttvvLLmm',  # 25
        'kWLsWLnnttvvmmtt',  # 26
        'kWLsksssssssksss',  # 27
        'kWLskdddkdddkddd',  # 28 ancient stone terrace drainage channel
        'kWLsLLLLLLLLLLLL',  # 29 inner step before south parapet
        'kWWWWLMYyWWWWkkk',  # 30 sunlit 3/4 top coping of south merlon (x=0..12) + notch (x=13..15)
        'kkkkkkjyjkkkkddd',  # 31 crisp deep undercut shadow beneath south coping (strong Gate F!)
        'kWLLmmggjLLmmdbk',  # 32 weathered south merlon face + shadowed embrasure slot
        'kWLmmkzWLnttvMYy',  # 33 narrow vertical arrow-slit ('z' at x=6) + ivy in embrasure!
        'kWLntkzWLtvvsjYY',  # 34 arrow-slit + cascading emerald ivy over embrasure sill
        'kWnvvksWLvvssyyj',  # 35
        'kWsssskssssssgjj',  # 36
        'kWLLLLLLLLLLLgLL',  # 37 continuous weathered stone parapet string-course
        'kssssssssssssjgss'[:16],  # 38 string-course fascia + hanging vine stem
        'kkkkkkkkkkkkkggk',  # 39 deep shadow groove above machicolation corbels
        'kdWWkdWWkdWWkjyk',  # 40 projecting ancient stone machicolation corbel tops (4px rhythm)
        'kdWLkdWLkdWLkyYk',  # 41 sunlit left / shaded right corbel brackets + hanging ivy!
        'kdLnzzLnzzLnzjyk',  # 42 deep murder-hole recesses ('zz' interior!) between stone corbels
        'kdsnzzsnzzsnzgjk',  # 43
        'kdsskssskssskggd',  # 44 corbel bracket toes
        'kdddkdddkdddkddd',  # 45 damp undercut shadow
        'eWWLLLnnLLLLnnLL',  # 46 weathered stone lower drip molding
        'ddkkkkddggddkkkk',  # 47 100% opaque damp stone soffit matching wall.ruin.pillar y=0!
    )

    m_rows = (
        '...kkkkMYykkk...',  # 00 3px left notch + 10px centered ancient merlon + 3px right notch!
        '...kWWLMYyyWk...',  # 01 sunlit merlon coping + lush emerald moss pad
        '...kWLmnyyjLk...',  # 02
        '...kWmmtggjmk...',  # 03
        '...ksssskkssk...',  # 04 coping front lip
        '...kdbbbccbbk...',  # 05 inner merlon shadow wall
        'kkkkdccccvvckkkk',  # 06 embrasure breastwork sills at x=0..2 & x=13..15 (seamless 6px notch!)
        'LWWkdbbbbbbbkWWL',  # 07 sunlit embrasure sills (col 0 'L' matches col 15 'L'!)
        'nssddddddddddssn',  # 08
        'kkkkkkkkkkkkkkkk',  # 09 north-parapet drop shadow
        'dddddddddddddddd',  # 10
        'ssssMYysssssssss',  # 11 moss tuft at terrace edge
        'WWWWjYYjWWWWLLWW',  # 12 sunlit walkable cracked ancient flagstone terrace (wraps W->W!)
        'LLLLyyjjLLLLmmLL',  # 13 (wraps L->L!)
        'mmttnnggmmttnnmm',  # 14 (wraps m->m!)
        'ttvvskLLttvvssnt'[:15] + 't',  # 15 weathered crack across flagstones
        'nnssskWLLmmttnns',  # 16
        'ssssskmttvvsssss',  # 17 horizontal flagstone joint
        'WWWWLLkWWWWLLLWW',  # 18 staggered sunlit flagstone course 2
        'LLmmttLWLLLmmtLL',  # 19
        'mmttnnLmmMYytnmm',  # 20 lush emerald moss pad rooted in cracked terrace joint!
        'nttvvsnntjYYyvnn',  # 21
        'sssssssssjyyjgss',  # 22 horizontal flagstone joint
        'WWLLkWWWWgjjgWWW',  # 23 staggered sunlit flagstone course 3
        'LLmmLWLLLmmttLLL',  # 24
        'mmttLmmttvvssmmm',  # 25
        'nttvLnttvvsssnnn',  # 26
        'ssssksssssssssss',  # 27
        'dddkdddkdddkdddd',  # 28 terrace drainage channel
        'LLLLLLLLLLLLLLLL',  # 29 inner step before south parapet
        'kkkWWWWMYyWWWkkk',  # 30 south merlon coping (x=3..12) + embrasure slots (x=0..2, 13..15)
        'dddkkkkjyjkkkddd',  # 31 crisp deep undercut shadow right at y=31 (Gate F pass!)
        'dbkWLLmggjLmmdbk',  # 32 south merlon face
        'MYyWLmkzWLntvMYy',  # 33 central arrow-slit ('z' at x=7) + lush ivy in embrasures!
        'jYYWLnkzWLtvsjYY',  # 34
        'yyjWnvksWLvssyyj',  # 35
        'gjjWsssksssssgjj',  # 36
        'LLLWLLLLLLLLLgLL',  # 37 weathered parapet string-course
        'ssjgssssssssjgss',  # 38 hanging vine tendrils
        'kkggkkkkkkkkkggk',  # 39 deep shadow groove
        'jykkdWWkdWWkdWWk',  # 40 ancient machicolation corbel tops + cascading ivy tendril!
        'yYkkdWLkdWLkdWLk',  # 41
        'jyzzdLnzzLnzzLnk',  # 42 murder-hole shadows ('zz' at x=2..3, 7..8, 11..12) + stone corbels
        'gjzzdsnzzsnzzsnk',  # 43
        'ggdkdssksssksssk',  # 44 corbel toes
        'ddddkdddkdddkddd',  # 45
        'nLLLLnnLLLLnnLLn',  # 46 weathered stone lower drip molding
        'kkkkddggddkkkkdd',  # 47 exact match with wall.ruin.pillar m_rows[0]!
    )

    r_rows = (
        '...kkkkyYMkkkkke',  # 00 (xx=15,yy=0)='e' 100% OPAQUE! 3px left notch + 13px right corner bastion!
        '...kWLyyYMLWWWWe',  # 01 sunlit right bastion merlon coping + emerald moss crown
        '...kLLjyyLmmLLWe',  # 02
        '...knmjggttmmLWe',  # 03
        '...kssskksssssse',  # 04
        '...kbbbccbbbbbde',  # 05
        'kkkkcccvvcccccde',  # 06 embrasure sill at x=0..2
        'LWWkbbbbbbbbbbde',  # 07
        'nsssddddddddddde',  # 08
        'kkkkkkkkkkkkksLWe'[:16],  # placeholder fixed below to exact 16-char strings
    )
    r_rows = (
        '...kkkkyYMkkkkke',  # 00 (xx=15,yy=0)='e' 100% OPAQUE!
        '...kWLyyYMLWWWWe',  # 01
        '...kLLjyyLmmLLWe',  # 02
        '...knmjggttmmLWe',  # 03
        '...kssskksssssse',  # 04
        '...kbbbccbbbbbde',  # 05
        'kkkkcccvvcccccde',  # 06
        'LWWkbbbbbbbbbbde',  # 07
        'nsssddddddddddde',  # 08
        'kkkkkkkkkkkksWLe',  # 09 north-parapet drop shadow + east rampart wall (x=12..15)
        'dddddddddddksWLe',  # 10
        'ssMYyssssssksWLe',  # 11
        'WWjYYjWWWWeksWLe',  # 12 sunlit walkable cracked ancient flagstone terrace
        'LLjjyymLLLWksWLe',  # 13
        'mgggnnttmmLLsWLe',  # 14
        'mLLksvvttmmLsYMe',  # 15 moss on east rampart wall
        'LLWksssnnnnsjyYe',  # 16
        'ttmkssssssksjyyk',  # 17
        'WWWLkLLLWWWWksLe',  # 18 staggered sunlit flagstone course 2
        'LLWLttmmLLWksWLe',  # 19
        'tmmLyYMmmLWksWLe',  # 20 lush moss cushion on cracked terrace
        'ttnjyYYjnnWksWLe',  # 21
        'sssgjyyjsssskWLe',  # 22
        'WWkgjjgWWkksWWLe',  # 23 staggered sunlit flagstone course 3
        'LLWWttmmLLWWsWLe',  # 24
        'mmLLvvttmLLWsWLe',  # 25
        'ttmmvvttnnLWsWLe',  # 26
        'sssksssssssksWLe',  # 27
        'dddkdddkdddksWLe',  # 28 drainage channel
        'LLLLLLLLLLLLsWLe',  # 29
        'kkkWWWWyYMWWWWke',  # 30 south corner bastion merlon coping (x=3..15)
        'dddkkkkjyjkkkkke',  # 31 crisp deep undercut shadow right at y=31 (Gate F pass!)
        'kbdmmLLjggmmLLWe',  # 32
        'MYyvttnLWzkmmLWe',  # 33 arrow-slit ('z' at x=9) + ivy in embrasure
        'jYYsvvtLWzktnLWe',  # 34
        'yyjssvvLWskvvnWe',  # 35
        'gjjsssssskssssWe',  # 36
        'LLgLLLLLLLLLLLWe',  # 37 parapet string-course
        'ssgjssssssssssse',  # 38
        'kggkkkkkkkkkkkke',  # 39
        'kyjkWWdkWWdkWWde',  # 40 machicolation corbel brackets + cascading ivy
        'kYykLWdkLWdkLWde',  # 41
        'kyjznLzznLzznLde',  # 42 murder-hole recesses ('zz' interior)
        'kjgznszznszznsde',  # 43
        'dggkssskssskssde',  # 44
        'dddkdddkdddkddde',  # 45
        'LLnnLLLLnnLLLWWd',  # 46
        'kkkkddggddkkkkdd',  # 47 100% opaque damp stone soffit matching wall.ruin.pillar y=0!
    )

    rows = [la + ma + ra for la, ma, ra in zip(l_rows, m_rows, r_rows)]
    return _render_rows(rows, leg, (48, 48))


# =============================================================================
# Exported BAROQUE_RUIN_ITEMS & BAROQUE_RUIN_BUILDERS Registries (All 6 Items)
# =============================================================================
_BAROQUE_EXTRA_RAMPS = ['marble', 'stucco', 'stone', 'iron', 'roof', 'shutter', 'cobble', 'ivy', 'wood']

BAROQUE_RUIN_ITEMS = {
    'wall.noble.crimson': _wall_schema(
        'wall.noble.crimson',
        '빈 바로크 적대리석 귀족 궁전벽 2층 (2F Viennese Baroque Crimson-Marble Palace)',
        '짙은 귀족풍 버건디·크림슨 적대리석(#582840/#863736/#8d3938) 궁전 벽면을 순백·아이보리 카라라 대리석 플루팅 필라스터와 24k 금박 코린트식 주두(#f7fdff/#ecd6c6/#f7e59c)가 감싸는 빈 바로크 2층 궁전벽(80×32). l·m·r 은 노란 모서리 로제트 없이 차분한 적대리석 사각 패널로 여백미를 살리고, w 는 백대리석 페디먼트와 연철·금장 줄리엣 발코니가 달린 장신 아치 프렌치 궁전창, d 는 금장 코퍼드 마호가니 쌍여닫이 대문이다.',
        [
            'l·m·w·d·r 전 조각 80×32 100% 불투명이며 바깥 경계까지 빈틈이 없다',
            'l·m·r 은 번잡한 노란 모서리 로제트 없이 차분한 적대리석 패널과 밝은 카라라 대리석 필라스터·금박 주두 대비가 또렷하다',
            'w 칸에 백대리석 페디먼트·아치형 프렌치 창·연철 금장 줄리엣 발코니가 선명하다',
            'd 칸에 아치형 채광창과 금장 코퍼드 쌍여닫이 궁전 대문이 선명하다',
        ],
        _BAROQUE_EXTRA_RAMPS,
    ),
    'wall.noble.crimson.ground': _wall_schema(
        'wall.noble.crimson.ground',
        '빈 바로크 적대리석 1층 기단벽 (1F Viennese Baroque Crimson-Marble Ground Colonnade)',
        '2층 wall.noble.crimson 과 수직 필라스터 열이 완벽히 일치하는 빈 바로크 적대리석·백대리석 1층 궁전 기단벽(80×32). 밴디드 카라라 대리석 필라스터와 정제된 적대리석 코스(l/m/r), 공중에 뜨는 2층용 줄리엣 코벨 브래킷 없이 백대리석 기단 창대 위에 반듯하게 안착한 장신 아치 프렌치 살롱창(w), 쌍 황금 벽등과 백대리석 계단을 갖춘 금장 아치 마호가니 궁전 정문(d).',
        [
            'l·m·w·d·r 전 조각 80×32 100% 불투명이며 2층 wall.noble.crimson 및 band.noble.balustrade 와 수직 필라스터 열이 정확히 일치한다',
            'w 칸 하단에 2층용 캔틸레버 코벨 브래킷이 없으며 장신 아치 프렌치 살롱창이 백대리석 기단 창대 위에 반듯하게 안착한다',
            'd 칸에 금장 아치 마호가니 쌍여닫이 궁전 정문과 넓은 백대리석 계단이 선명하다',
        ],
        _BAROQUE_EXTRA_RAMPS,
    ),
    'roof.noble.dome_gold': {
        'id': 'roof.noble.dome_gold',
        'wave': 'roof',
        'kind': 'set',
        'title': '귀족 금장 돔·쿠폴라 망사드 지붕 (Gilded Cupola Lantern & Baroque Mansard Roof)',
        'size': [5, 3],
        'layer': 'upper',
        'walk': '★ 사람 뒤로 지나감(그림이 사람 위)',
        'brief': '빈·파리 황실 궁전 양식의 좌우 완전 대칭 직선 45° 청흑철 슬레이트 망사드 & 24k 금장 돔·쿠폴라 랜턴 지붕(80×48, l 32×48 · m 16×48 · r 32×48, end=2, qTopRow=False). 상부 지붕 데크(y=0..18)에 황금 리브 쿠폴라 채광 랜턴·금장 용마루 크레스팅(#f7e59c/#da8437/#c97a33)과 좌우 끝 45° 모서리까지 끊김 없이 이어지는 전폭 금장 커브 레일(y=16..17)을 얹고, 하부 슬레이트 스커트(y=19..47)에 l·m·r 동일 기준선(y=24..39, 10×16px)의 금장·백대리석 루카른 지붕창을 일렬 배치했다.',
        'accept': [
            '좌우 완전 대칭(op_l == op_r[:, ::-1]) 직선 45° 사선 베벨과 용마루 비율 >= 0.45(4칸 0.469 · 5칸 0.575 · 6칸 0.646)를 충족한다',
            '상부 데크(y=0..18)에 금장 리브 바로크 쿠폴라 랜턴·용마루 크레스팅과 전폭 금장 커브 레일이 선명하다',
            'l·m·r 의 백대리석·금장 루카른 지붕창(10×16px)이 동일 높이(y=24..39)로 정렬된다',
        ],
        'extraRamps': list(_BAROQUE_EXTRA_RAMPS),
        'pieces': [
            {'id': 'l', 'role': 'l', 'title': '왼끝(모임 사선)', 'at': [0, 0], 'size': [2, 3], 'kind': 'roof', 'qMin': 0.6, 'qTopRow': False},
            {'id': 'm', 'role': 'm', 'title': '가운데(쿠폴라 반복)', 'at': [2, 0], 'size': [1, 3], 'kind': 'roof', 'tileable': 'x'},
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
    'wall.ruin.pillar': _wall_schema(
        'wall.ruin.pillar',
        '고대 이끼 대열주 신전 회랑벽 1층 (1F Ancient Mossy Temple Colonnade)',
        '풍화된 6px 원통형 플루팅 고대 도리아·이오니아식 거대 석주(#37383c..#dee0dd)가 모든 칸 경계마다 늘어서 깊은 암영의 신전 주랑 감실(m/w)을 감싸는 고대 이끼 대열주 신전 회랑벽 1층(80×32). 금 간 석조 아키트레이브, 기둥을 감고 흘러내리는 에메랄드 이끼·덩굴(#264d2c..#a8ca5c), 고대 봉헌 석비 감실(m), 열주 회랑 개구부(w), 조각 페디먼트와 청동 장식 삼나무 성소 정문·이끼 돌계단(d), 중후한 석주 주초와 스타일로베이트 기단(y=26..31).',
        [
            'l·m·w·d·r 전 조각 80×32 100% 불투명이며 칸 이음마다 6px 원통형 플루팅 신전 대열주가 매끄럽게 성립한다',
            '깊은 암영의 회랑 감실(m/w)과 밝은 플루팅 석주·에메랄드 이끼 대비로 1배율에서도 고대 신전 열주랑으로 읽힌다',
            'd 칸에 조각 석조 페디먼트 성소 정문과 이끼 낀 석조 계단이 선명하다',
        ],
        ['stone', 'cobble', 'marble', 'ivy', 'wood', 'iron'],
    ),
    'wall.ruin.pillar.upper': _wall_schema(
        'wall.ruin.pillar.upper',
        '고대 이끼 대열주 신전 상층벽 2층 (2F Flush Ancient Mossy Temple Upper Colonnade)',
        '1층 wall.ruin.pillar 의 6px 플루팅 대열주 열과 수직으로 완벽히 맞물리는 상층 전용 고대 이끼 신전 열주랑벽(80×32). 조각 이오니아식 볼류트 주두와 덴틸 코니스, 상층 아치 회랑 갤러리(m/w), 상층 성소 문(d)을 갖추고 하단 y=26..31 돌출 기단·접지선을 완전히 제거해 평탄한 석재 코스와 연속 석주로 마감했다.',
        [
            '하단 y=26..31 이 돌출 기단이나 어두운 접지선 없이 평탄한 석재·연속 플루팅 석주로 마감되어 1층 wall.ruin.pillar 위에 이음매 없이 적층된다',
            '전 조각 80×32 100% 불투명하며 이오니아식 볼류트 주두·아치 회랑 감실·이끼 덩굴이 선명하다',
        ],
        ['stone', 'cobble', 'marble', 'ivy', 'wood', 'iron'],
    ),
    'roof.ruin.crenel_mossy': _crenel_roof_schema(
        'roof.ruin.crenel_mossy',
        '고대 이끼 폐허 성벽 흉벽 (Ancient Mossy Fortress Battlement Roof)',
        '3/4 탑뷰 고대 풍화 석조 폐허 성벽·신전 요새 흉벽 평지붕(48×48, end=1, qTopRow=False, qMin=0.72). 바깥 위 모서리 l(0,0)·r(15,0) 를 100% 불투명하게 닫은 풍화 석조 북쪽 톱니 흉벽과 에메랄드 이끼 군락(y=0..8), 금 간 고대 판석과 이끼 패드가 자라는 보행 테라스(y=9..29), 남쪽 총안 흉벽·돌출 마시쿨라시옹 석조 코벨과 늘어뜨린 담쟁이 덩굴(y=30..47).',
        [
            'l(xx=0, yy=0) 과 r(xx=15, yy=0) 바깥 위 모서리가 100% 불투명하며 qMin >= 0.72 를 넉넉히 통과한다',
            '금 간 고대 판석 테라스(y=9..29)와 에메랄드 이끼 군락이 3/4 윗면으로 또렷이 읽힌다',
            '남쪽 흉벽·마시쿨라시옹 코벨과 처진 덩굴(y=30..47)이 wall.ruin.pillar / wall.ruin.pillar.upper 상단과 매끄럽게 맞물린다',
        ],
        ['stone', 'cobble', 'marble', 'ivy', 'iron'],
    ),
}

BAROQUE_RUIN_BUILDERS = {
    'wall.noble.crimson': cand_wall_noble_crimson,
    'wall.noble.crimson.ground': cand_wall_noble_crimson_ground,
    'roof.noble.dome_gold': cand_roof_noble_dome_gold,
    'wall.ruin.pillar': cand_wall_ruin_pillar,
    'wall.ruin.pillar.upper': cand_wall_ruin_pillar_upper,
    'roof.ruin.crenel_mossy': cand_roof_ruin_crenel_mossy,
}

CANDIDATES = {item_id: {'A': fn} for item_id, fn in BAROQUE_RUIN_BUILDERS.items()}
