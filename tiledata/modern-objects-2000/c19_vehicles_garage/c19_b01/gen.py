#!/usr/bin/env python3
"""1-Pass blank-slate pixel-art generator for Modern Objects 2000 - Batch c19_b01.

10 urban-standard `car-side` (4x2 tiles = 64x32 px, body width 56..60 px) modern
Korean sedans, SUVs, EV crossover, hatchback, kei box-car, sports coupe, and wagon.
Anchored to `mc-prop-kr-porter-blue-r.png` 3/4 top-down orthographic side-view grammar
and 100% locked to `harness/object-gen-v2/palettes/fable-city.json` (pv=0, av=0, #000000=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"

W, H = 64, 32


def _hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    s = hx.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {k: [_hex_to_rgba(c) for c in cols] for k, cols in data["ramps"].items()}


R = _load_ramps()


class CarCanvas:
    """Longitudinal (u=0 rear .. u=length-1 front, y=0 top .. 31 bottom) 3/4 car canvas.

    Maps longitudinal `u` cleanly to screen `x` for either right-facing or left-facing
    vehicles while keeping screen-space top-left lighting (cast shadow offset, diagonal
    glass specular streaks, wheel rim highlights) strictly consistent.
    """

    def __init__(self, x0: int, length: int, facing: str = "right") -> None:
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.px = self.im.load()
        self.x0 = x0
        self.length = length
        self.facing = facing

    def ux(self, u: int) -> int:
        if self.facing == "right":
            return self.x0 + u
        return self.x0 + (self.length - 1 - u)

    def put_xy(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            self.px[x, y] = col

    def get_xy(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < W and 0 <= y < H:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def put(self, u: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.put_xy(self.ux(u), y, col)

    def hspan(self, u0: int, u1: int, y: int, col: tuple[int, int, int, int]) -> None:
        a, b = min(u0, u1), max(u0, u1)
        for u in range(a, b + 1):
            self.put(u, y, col)

    def vspan(self, u: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        a, b = min(y0, y1), max(y0, y1)
        for y in range(a, b + 1):
            self.put(u, y, col)

    def rect(self, u0: int, y0: int, u1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        ua, ub = min(u0, u1), max(u0, u1)
        ya, yb = min(y0, y1), max(y0, y1)
        for y in range(ya, yb + 1):
            for u in range(ua, ub + 1):
                self.put(u, y, col)

    def cast_shadow(self, y_core_top: int = 26) -> None:
        """Opaque 2-tone ground shadow shifted +1px down-right for top-left sun."""
        sx0 = self.x0 + 1
        sx1 = self.x0 + self.length - 1
        core = R["asphalt"][0]
        rim = R["asphalt"][1]
        for y in range(y_core_top, 30):
            inset = 1 if y == y_core_top else (2 if y == 29 else 0)
            for x in range(sx0 + inset + 1, min(W - 1, sx1 - inset + 1)):
                self.put_xy(x, y, core)
        for x in range(sx0 + 3, min(W - 2, sx1)):
            self.put_xy(x, 30, rim)
        if sx1 < W - 1:
            self.put_xy(sx1, 28, rim)
            self.put_xy(sx1 - 1, 29, rim)
        self.put_xy(sx0 + 1, 28, rim)

    def wheel(
        self,
        u_center: int,
        cy: int = 24,
        size: str = "std",
        rim_style: str = "alloy",
        arch_col: tuple[int, int, int, int] | None = None,
        cladding_col: tuple[int, int, int, int] | None = None,
    ) -> None:
        """Crisp wheel-well cutout, dark rubber tire, and top-left lit alloy rim."""
        cx = self.ux(u_center)
        well = arch_col or R["kuro"][0]
        tire_dk = R["kuro"][0]
        tire_mid = R["kuro"][1]
        tire_hi = R["kuro"][2]

        if size == "small":  # Petite 7x7 kei box-car wheel
            for dy, hw in [(-4, 3), (-3, 4), (-2, 4), (-1, 4), (0, 4), (1, 4)]:
                for dx in range(-hw, hw + 1):
                    self.put_xy(cx + dx, cy + dy, well)
            spans = {-3: 2, -2: 3, -1: 3, 0: 3, 1: 3, 2: 3, 3: 2}
            for dy, hw in spans.items():
                for dx in range(-hw, hw + 1):
                    c = tire_hi if (dy <= -2 and dx <= 0) else (tire_dk if dy >= 2 else tire_mid)
                    self.put_xy(cx + dx, cy + dy, c)
            # Crisp 3x3 rounded alloy hubcap with dark center lug
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    c = R["white"][6] if (dx + dy < 0) else R["steel"][5]
                    self.put_xy(cx + dx, cy + dy, c)
            self.put_xy(cx, cy, R["kuro"][2])
            return

        if size == "chunky":  # 10px rugged off-road SUV wheel
            if cladding_col is not None:
                for dy, hw in [(-6, 4), (-5, 5), (-4, 6), (-3, 6), (-2, 6), (-1, 6), (0, 6)]:
                    for dx in range(-hw, hw + 1):
                        if abs(dx) >= hw - 1 or dy <= -5:
                            self.put_xy(cx + dx, cy + dy, cladding_col)
            for dy, hw in [(-5, 4), (-4, 5), (-3, 5), (-2, 5), (-1, 5), (0, 5)]:
                for dx in range(-hw, hw + 1):
                    self.put_xy(cx + dx, cy + dy, well)
            tire_spans = {-4: 2, -3: 3, -2: 4, -1: 4, 0: 4, 1: 4, 2: 4, 3: 3, 4: 2}
            for dy, hw in tire_spans.items():
                for dx in range(-hw, hw + 1):
                    is_edge = abs(dx) == hw or abs(dy) >= 3
                    if is_edge and ((dx + dy) % 2 == 0) and dy < 3:
                        c = tire_hi if dy < 0 else tire_mid
                    elif dy <= -2 and dx <= 1:
                        c = tire_hi
                    elif dy >= 3:
                        c = tire_dk
                    else:
                        c = tire_mid
                    self.put_xy(cx + dx, cy + dy, c)
            rim_spans = {-2: 1, -1: 2, 0: 2, 1: 2, 2: 1}
            for dy, hw in rim_spans.items():
                for dx in range(-hw, hw + 1):
                    c = R["straw"][3] if (dx + dy < 0) else R["flagstone"][2]
                    self.put_xy(cx + dx, cy + dy, c)
            self.put_xy(cx, cy, R["kuro"][1])
            return

        # Standard 9x9 wheel (`cy=24` -> y=20..28)
        if cladding_col is not None:
            for dy, hw in [(-5, 4), (-4, 5), (-3, 6), (-2, 6), (-1, 6), (0, 6)]:
                for dx in range(-hw, hw + 1):
                    if abs(dx) >= hw - 1 or dy == -5:
                        self.put_xy(cx + dx, cy + dy, cladding_col)
        for dy, hw in [(-4, 4), (-3, 5), (-2, 5), (-1, 5), (0, 5)]:
            for dx in range(-hw, hw + 1):
                self.put_xy(cx + dx, cy + dy, well)

        tire_spans = {-4: 2, -3: 3, -2: 4, -1: 4, 0: 4, 1: 4, 2: 4, 3: 3, 4: 2}
        for dy, hw in tire_spans.items():
            for dx in range(-hw, hw + 1):
                if dy <= -3 and dx <= 1:
                    c = tire_hi
                elif dy >= 3:
                    c = tire_dk
                else:
                    c = tire_mid
                self.put_xy(cx + dx, cy + dy, c)

        rim_spans = {-2: 1, -1: 2, 0: 2, 1: 2, 2: 1}
        for dy, hw in rim_spans.items():
            for dx in range(-hw, hw + 1):
                if rim_style == "chrome":
                    c = R["white"][6] if (dx + dy <= -1) else (R["steel"][5] if (dx + dy <= 1) else R["steel"][3])
                elif rim_style == "aero":
                    c = R["coolwhite"][5] if ((dx + dy) % 2 == 0) else R["kuro"][2]
                elif rim_style == "sport":
                    # Diagonal X-spoke performance gunmetal/silver rim
                    c = R["steel"][5] if (abs(dx) == abs(dy)) else R["kuro"][2]
                else:
                    c = R["steel"][6] if (dx + dy <= -1) else (R["steel"][5] if (dx + dy <= 0) else R["steel"][4])
                self.put_xy(cx + dx, cy + dy, c)

        if rim_style == "sport":
            # Vivid crimson brake caliper glint visible behind spokes!
            cal_dx = -1 if self.facing == "right" else 1
            self.put_xy(cx + cal_dx, cy, R["red"][3])
            self.put_xy(cx, cy, R["steel"][6])
        elif rim_style == "aero":
            self.put_xy(cx, cy, R["teal"][4])
        else:
            self.put_xy(cx, cy, R["kuro"][2])

    def glass_glints(self, x_min: int, x_max: int, y_min: int, y_max: int) -> None:
        """Apply crisp top-left `/` diagonal specular streaks onto existing glass pixels."""
        glass_set = set(R["glass"][:4])
        xa, xb = min(x_min, x_max), max(x_min, x_max)
        for y in range(y_min, y_max + 1):
            for x in range(xa, xb + 1):
                cur = self.get_xy(x, y)
                if cur in glass_set:
                    phase = (x + y) % 9
                    if phase == 0:
                        self.put_xy(x, y, R["glass"][5])
                    elif phase == 1:
                        self.put_xy(x, y, R["glass"][4])
                    elif phase == 5:
                        self.put_xy(x, y, R["glass"][3])

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.im.save(out)
        return out


def build_three_box_sedan(
    item_id: str,
    *,
    x0: int,
    length: int,
    facing: str,
    p_out: tuple[int, int, int, int],
    p_dk: tuple[int, int, int, int],
    p_mid: tuple[int, int, int, int],
    p_lt: tuple[int, int, int, int],
    p_roof: tuple[int, int, int, int],
    p_hi: tuple[int, int, int, int],
    p_seam: tuple[int, int, int, int],
    trim_col: tuple[int, int, int, int],
    rim_style: str = "alloy",
    chrome_rocker: bool = False,
) -> Path:
    """Shared 3/4 orthographic 3-box sedan builder with seamless roof/pillar/hood flow."""
    c = CarCanvas(x0, length, facing)
    c.cast_shadow(26)

    L = length
    u_roof_start = 15
    u_roof_end = L - 21
    u_nose = L - 1

    # 1) 3/4 SUNLIT ROOF DECK (y=5..10, 6px deep top plane!)
    c.hspan(u_roof_start + 1, u_roof_end - 1, 5, p_out)
    for y in range(6, 10):
        pad = 0 if y >= 7 else 1
        col = p_hi if y == 6 else p_roof
        c.hspan(u_roof_start + pad, u_roof_end - pad, y, col)
    # Subtle longitudinal roof panel stamping seam so the 3/4 roof deck reads with crisp depth
    c.hspan(u_roof_start + 3, u_roof_end - 3, 8, p_seam)
    c.hspan(u_roof_start, u_roof_end, 10, p_hi)
    c.put(u_roof_start, 6, p_out)
    c.put(u_roof_end, 6, p_out)
    # Shark-fin antenna at rear of 3/4 roof slab
    c.put(u_roof_start + 3, 5, p_dk)
    c.put(u_roof_start + 4, 6, p_mid)

    # 2) SEAMLESS 3/4 REAR BACKLIGHT GLASS, BODY C-PILLAR & SUNLIT TRUNK DECK
    # Far-side rear glass slopes from (u_roof_start-1, y=6) down to (u_roof_start-6, y=11)
    for dy, y in enumerate(range(6, 12)):
        ug0 = u_roof_start - 1 - dy
        c.hspan(ug0, u_roof_start - 1, y, R["glass"][1] if y < 9 else R["glass"][2])
        c.put(ug0 - 1, y, p_out)
    # Trunk top plane (y=11..15) meets the rear glass cleanly at u = u_roof_start - 7
    u_trunk_cowl = u_roof_start - 6
    c.hspan(4, u_trunk_cowl, 11, p_out)
    for y in range(12, 16):
        u_rear = 2 if y >= 13 else 3
        u_end = u_roof_start - 6 + (y - 11)
        c.hspan(u_rear, u_end, y, p_roof if y < 15 else p_hi)
        c.put(u_rear - 1, y, p_out)

    # 3) SEAMLESS 3/4 FRONT WINDSHIELD, BODY A-PILLAR & SUNLIT HOOD DECK
    # Far-side windshield slopes from (u_roof_end+1, y=6) to (u_roof_end+6, y=11), meeting hood cowl!
    for dy, y in enumerate(range(6, 16)):
        uw0 = u_roof_end + 1 + max(0, y - 10)
        uw1 = u_roof_end + 1 + min(6, dy) + max(0, y - 11)
        c.hspan(uw0, uw1, y, R["glass"][2] if dy < 4 else R["glass"][1])
        if y <= 11:
            c.put(uw1 + 1, y, p_out)

    # Sunlit 3/4 hood top plane (y=11..16) connects directly to windshield cowl with zero notch!
    u_hood_cowl = u_roof_end + 7
    c.hspan(u_hood_cowl, u_nose - 4, 11, p_out)
    for y in range(12, 17):
        u_start = u_hood_cowl + (y - 12)
        u_end = u_nose - (3 if y == 12 else (2 if y == 13 else 1))
        col = p_hi if y in (12, 16) else p_roof
        c.hspan(u_start, u_end, y, col)
        c.put(u_end + 1, y, p_out)
    c.hspan(u_hood_cowl + 3, u_nose - 4, 14, p_seam)

    # 4) SIDE CABIN GREENHOUSE + SLANTED BODY C-PILLAR & A-PILLAR (y=11..16)
    c.hspan(u_roof_start - 1, u_roof_end + 1, 11, trim_col)
    for y in range(12, 17):
        dy = y - 11
        g0 = u_roof_start - dy + 1
        g1 = u_roof_end + dy
        c.hspan(g0, g1, y, R["glass"][1] if y >= 14 else R["glass"][2])
        # Slanted body-colored C-pillar (rear) & A-pillar (front)
        c.hspan(g0 - 3, g0 - 1, y, p_lt)
        c.put(g0 - 1, y, trim_col)
        c.hspan(g1 + 1, g1 + 2, y, p_hi if y <= 14 else p_lt)
    if trim_col != R["kuro"][1]:
        c.hspan(u_roof_start - 5, u_roof_end + 5, 16, trim_col)

    # B-pillar between front & rear doors
    u_bpillar = (u_roof_start + u_roof_end) // 2
    c.rect(u_bpillar, 12, u_bpillar + 1, 16, R["kuro"][1])

    c.glass_glints(1, W - 2, 6, 16)

    # Near-side wing mirror at A-pillar base
    c.rect(u_roof_end + 3, 15, u_roof_end + 5, 16, p_hi)
    c.put(u_roof_end + 3, 17, R["kuro"][1])

    # 5) SCULPTED LOWER BODY SIDE FACE, DOORS & BUMPERS (y=17..25)
    for y in range(17, 25):
        u0 = 1 if y >= 18 else 2
        u1 = u_nose if y >= 18 else u_nose - 1
        if y == 17:
            col = p_hi if not chrome_rocker else p_lt
        elif y in (18, 19):
            col = p_lt
        elif y in (20, 21, 22):
            col = p_mid
        else:
            col = p_dk
        c.hspan(u0, u1, y, col)
        c.put(u0 - 1, y, p_out)
        if u1 + 1 < L:
            c.put(u1 + 1, y, p_out)
    c.hspan(2, u_nose - 1, 25, p_out)
    if chrome_rocker:
        c.hspan(15, L - 16, 23, R["steel"][5])

    # Door shutlines & crisp 2px handles
    u_door_rear = u_roof_start - 3
    u_door_mid = u_bpillar
    u_door_front = u_roof_end + 5
    for ud in (u_door_rear, u_door_mid, u_door_front):
        c.vspan(ud, 17, 23, p_dk)
    c.hspan(u_door_rear + 3, u_door_rear + 4, 18, trim_col if chrome_rocker else p_dk)
    c.hspan(u_door_mid + 3, u_door_mid + 4, 18, trim_col if chrome_rocker else p_dk)

    # 6) HEADLIGHTS, FRONT GRILLE & TAILLIGHTS
    c.rect(u_nose - 2, 16, u_nose, 18, R["white"][6])
    c.put(u_nose - 3, 17, R["glass"][6])
    c.put(u_nose - 2, 18, R["orange"][4])
    c.rect(u_nose - 1, 20, u_nose, 23, R["kuro"][1])
    c.put(u_nose - 1, 22, R["steel"][5] if chrome_rocker else R["glass"][5])

    c.rect(0, 16, 2, 18, R["red"][3])
    c.put(1, 16, R["red"][4])
    c.put(2, 17, R["white"][5])
    c.hspan(0, 2, 23, R["kuro"][1])
    c.put(1, 24, R["steel"][5])

    # 7) TWIN WHEELS & ALLOY RIMS
    c.wheel(11, cy=24, size="std", rim_style=rim_style)
    c.wheel(L - 12, cy=24, size="std", rim_style=rim_style)

    return c.save(item_id)


# ---------------------------------------------------------------------------
# 1. mo2k-c19-sedan-white-s - Pearl-white modern Korean sedan (facing right)
# ---------------------------------------------------------------------------
def gen_sedan_white() -> Path:
    return build_three_box_sedan(
        "mo2k-c19-sedan-white-s",
        x0=2,
        length=58,
        facing="right",
        p_out=R["coolwhite"][0],
        p_dk=R["coolwhite"][2],
        p_mid=R["coolwhite"][4],
        p_lt=R["white"][5],
        p_roof=R["white"][5],
        p_hi=R["white"][6],
        p_seam=R["coolwhite"][3],
        trim_col=R["kuro"][1],
        rim_style="alloy",
    )


# ---------------------------------------------------------------------------
# 2. mo2k-c19-sedan-black-s - Charcoal-black executive luxury sedan (right)
# ---------------------------------------------------------------------------
def gen_sedan_black() -> Path:
    return build_three_box_sedan(
        "mo2k-c19-sedan-black-s",
        x0=2,
        length=60,
        facing="right",
        p_out=R["kuro"][0],
        p_dk=R["kuro"][1],
        p_mid=R["kuro"][2],
        p_lt=R["kuro"][3],
        p_roof=R["kuro"][4],
        p_hi=R["kuro"][5],
        p_seam=R["kuro"][3],
        trim_col=R["steel"][6],
        rim_style="chrome",
        chrome_rocker=True,
    )


# ---------------------------------------------------------------------------
# 3. mo2k-c19-sedan-navy-s - Deep-navy family commuter sedan (facing left)
# ---------------------------------------------------------------------------
def gen_sedan_navy() -> Path:
    return build_three_box_sedan(
        "mo2k-c19-sedan-navy-s",
        x0=3,
        length=58,
        facing="left",
        p_out=R["navy"][0],
        p_dk=R["navy"][1],
        p_mid=R["navy"][2],
        p_lt=R["navy"][3],
        p_roof=R["navy"][4],
        p_hi=R["navy"][5],
        p_seam=R["navy"][3],
        trim_col=R["kuro"][1],
        rim_style="alloy",
    )


# ---------------------------------------------------------------------------
# 4. mo2k-c19-suv-silver-s - Metallic-silver compact SUV with black roof rails
# ---------------------------------------------------------------------------
def gen_suv_silver() -> Path:
    L = 58
    c = CarCanvas(3, L, "right")
    c.cast_shadow(26)

    p_out = R["steel"][1]
    p_dk = R["steel"][2]
    p_mid = R["steel"][4]
    p_lt = R["steel"][5]
    p_hi = R["steel"][6]

    # Higher boxy SUV 3/4 roof plane (y=4..10, 7px deep!)
    u_r0, u_r1 = 5, 37
    c.hspan(u_r0 + 1, u_r1 - 1, 4, p_out)
    for y in range(5, 10):
        c.hspan(u_r0, u_r1, y, p_hi if y in (5, 9) else p_lt)
    c.hspan(u_r0 + 3, u_r1 - 3, 7, p_mid)
    c.hspan(u_r0, u_r1, 10, R["white"][6])
    # Raised matte-black far & near roof rails
    c.hspan(u_r0 + 2, u_r1 - 2, 3, R["kuro"][1])
    for post in (u_r0 + 3, (u_r0 + u_r1) // 2, u_r1 - 3):
        c.put(post, 4, R["kuro"][0])
        c.put(post, 9, R["kuro"][0])
    c.hspan(u_r0 + 2, u_r1 - 2, 9, R["kuro"][2])

    # 3/4 Rear tailgate spoiler & rear glass wedge
    c.hspan(3, 5, 5, p_lt)
    for dy, y in enumerate(range(6, 16)):
        ug = max(2, 4 - dy // 3)
        c.hspan(ug, 5, y, R["glass"][1])
        c.put(ug - 1, y, p_out)

    # Seamless 3/4 windshield (y=5..15) flowing straight onto muscular SUV hood (y=11..16)
    for dy, y in enumerate(range(5, 16)):
        uw0 = u_r1 + 1 + max(0, y - 10)
        uw1 = u_r1 + 1 + min(6, dy) + max(0, y - 11)
        c.hspan(uw0, uw1, y, R["glass"][2] if dy < 4 else R["glass"][1])
        if y <= 11:
            c.put(uw1 + 1, y, p_out)

    u_hood0 = u_r1 + 7
    c.hspan(u_hood0, L - 4, 11, p_out)
    for y in range(12, 17):
        u1 = L - (3 if y == 12 else 2)
        c.hspan(u_hood0 + max(0, y - 13), u1, y, p_hi if y in (12, 16) else p_lt)
        c.put(u1 + 1, y, p_out)
    c.hspan(u_hood0 + 2, L - 5, 14, p_mid)

    # 3-window SUV greenhouse + slanted body D-pillar & A-pillar
    c.hspan(6, u_r1 + 1, 11, R["kuro"][1])
    for y in range(12, 17):
        dy = y - 11
        g1 = u_r1 + dy
        c.hspan(6, g1, y, R["glass"][1] if y >= 14 else R["glass"][2])
        c.hspan(4, 6, y, p_lt)  # D-pillar
        c.hspan(g1 + 1, g1 + 2, y, p_hi if y <= 14 else p_lt)  # A-pillar
    c.rect(14, 12, 15, 16, p_mid)  # C-pillar
    c.rect(26, 12, 27, 16, R["kuro"][1])  # B-pillar
    c.glass_glints(1, W - 2, 5, 16)
    c.rect(u_r1 + 3, 15, u_r1 + 5, 16, p_hi)

    # Lower SUV body + black lower rocker cladding + silver skid plates
    for y in range(17, 25):
        u0, u1 = 1, L - 2
        if y == 17:
            col = p_hi
        elif y in (18, 19):
            col = p_lt
        elif y in (20, 21, 22):
            col = p_mid
        else:
            col = R["kuro"][1]
        c.hspan(u0, u1, y, col)
        c.put(0, y, p_out)
        c.put(u1 + 1, y, p_out)
    c.hspan(2, L - 2, 25, R["kuro"][0])
    c.hspan(2, 6, 24, R["steel"][5])
    c.hspan(L - 7, L - 3, 24, R["steel"][5])

    for ud in (15, 27, u_r1 + 4):
        c.vspan(ud, 17, 22, p_dk)
    c.hspan(18, 19, 18, p_dk)
    c.hspan(30, 31, 18, p_dk)

    c.rect(L - 3, 16, L - 1, 18, R["white"][6])
    c.put(L - 2, 18, R["orange"][4])
    c.rect(L - 2, 19, L - 1, 23, R["kuro"][0])
    c.rect(0, 15, 2, 18, R["red"][3])
    c.put(1, 15, R["red"][4])
    c.put(1, 17, R["white"][5])

    c.wheel(11, cy=24, size="std", rim_style="alloy", cladding_col=R["kuro"][1])
    c.wheel(L - 12, cy=24, size="std", rim_style="alloy", cladding_col=R["kuro"][1])
    return c.save("mo2k-c19-suv-silver-s")


# ---------------------------------------------------------------------------
# 5. mo2k-c19-suv-olive-s - Olive boxy off-road SUV + roof cargo rack & spare
# ---------------------------------------------------------------------------
def gen_suv_olive() -> Path:
    L = 59  # u=0..2 rear spare tire, u=3..58 boxy 4x4 body
    c = CarCanvas(2, L, "right")
    c.cast_shadow(26)

    p_out = R["moss"][0]
    p_dk = R["moss"][1]
    p_mid = R["moss"][2]
    p_lt = R["moss"][3]
    p_hi = R["moss"][4]

    u_r0, u_r1 = 5, 38
    c.hspan(u_r0, u_r1, 4, p_out)
    for y in range(5, 10):
        c.hspan(u_r0, u_r1, y, p_hi if y in (5, 9) else p_lt)
    c.hspan(u_r0, u_r1, 10, R["moss"][5])

    # Cargo basket rails & strapped expedition crate on top of 3/4 roof deck
    c.rect(11, 3, 27, 7, R["cedar"][3])
    c.hspan(12, 26, 3, R["cedar"][5])
    c.vspan(16, 3, 7, R["orange"][3])
    c.vspan(22, 3, 7, R["orange"][3])
    c.hspan(u_r0 + 3, u_r1 - 3, 2, R["kuro"][0])
    c.hspan(u_r0 + 2, u_r1 - 2, 4, R["kuro"][1])
    c.hspan(u_r0 + 2, u_r1 - 2, 8, R["kuro"][0])
    for rx in range(u_r0 + 3, u_r1 - 1, 5):
        c.vspan(rx, 3, 8, R["kuro"][1])
    c.put(u_r1 - 2, 3, R["yellow"][4])
    c.put(u_r1 - 2, 7, R["yellow"][4])

    # Upright boxy 3/4 windshield (y=5..15) meeting flat muscular 4x4 hood cleanly
    for dy, y in enumerate(range(5, 16)):
        uw0 = u_r1 + 1 + (y - 5) // 3
        uw1 = u_r1 + 2 + min(4, (y - 5) // 2) + max(0, y - 11)
        c.hspan(uw0, uw1, y, R["glass"][2] if dy < 4 else R["glass"][1])
        if y <= 11:
            c.put(uw1 + 1, y, p_out)

    u_hood0 = u_r1 + 5
    c.hspan(u_hood0, L - 3, 11, p_out)
    for y in range(12, 17):
        c.hspan(u_hood0 + (y - 12) // 2, L - 2, y, p_hi if y in (12, 16) else p_lt)
        c.put(L - 1, y, p_out)
    c.rect(u_hood0 + 3, 13, u_hood0 + 8, 14, R["kuro"][1])

    # Boxy vertical side windows + olive pillars
    c.vspan(4, 5, 16, p_out)
    c.hspan(5, u_r1, 11, p_dk)
    for y in range(12, 17):
        u_ap = u_r1 + 1 + (y - 11) // 3
        c.hspan(6, u_ap, y, R["glass"][1])
        c.hspan(u_ap, u_ap + 1, y, p_lt)  # Boxy olive A-pillar
    for pil in (5, 15, 16, 27, 28):
        c.vspan(pil, 11, 16, p_mid if pil in (5, 15, 27) else R["kuro"][1])
    c.glass_glints(1, W - 2, 5, 16)
    c.rect(u_r1 + 2, 14, u_r1 + 3, 16, R["kuro"][1])

    for y in range(17, 25):
        col = p_hi if y == 17 else (p_lt if y <= 19 else (p_mid if y <= 22 else R["kuro"][1]))
        c.hspan(4, L - 2, y, col)
        c.put(3, y, p_out)
        c.put(L - 1, y, p_out)
    c.hspan(4, L - 2, 25, R["kuro"][0])

    # Tailgate-mounted rear spare tire (u=0..3, y=13..22)
    c.rect(1, 13, 3, 22, R["kuro"][1])
    c.vspan(0, 14, 21, R["kuro"][0])
    c.vspan(2, 15, 20, R["kuro"][2])
    c.vspan(1, 16, 19, R["straw"][3])

    for ud in (16, 28, u_r1 + 3):
        c.vspan(ud, 17, 22, p_dk)
    c.hspan(18, 19, 18, R["kuro"][1])
    c.hspan(30, 31, 18, R["kuro"][1])

    c.rect(L - 2, 16, L - 1, 18, R["yellow"][5])
    c.put(L - 2, 19, R["orange"][4])
    c.rect(L - 2, 21, L - 1, 24, R["kuro"][1])
    c.rect(3, 18, 4, 21, R["red"][3])

    c.wheel(13, cy=24, size="chunky", cladding_col=R["kuro"][1])
    c.wheel(L - 11, cy=24, size="chunky", cladding_col=R["kuro"][1])
    return c.save("mo2k-c19-suv-olive-s")


# ---------------------------------------------------------------------------
# 6. mo2k-c19-ev-mint-s - Pastel-mint & black-roof Korean EV crossover (right)
# ---------------------------------------------------------------------------
def gen_ev_mint() -> Path:
    L = 58
    c = CarCanvas(3, L, "right")
    c.cast_shadow(26)

    p_out = R["teal"][1]
    p_dk = R["teal"][2]
    p_mid = R["teal"][4]
    p_lt = R["teal"][5]
    p_hi = R["white"][6]

    # Contrasting glossy black floating 3/4 solar roof (y=5..10, Ioniq-5 inspired)
    u_r0, u_r1 = 7, 38
    c.hspan(u_r0 + 1, u_r1 - 1, 5, R["kuro"][0])
    for y in range(6, 10):
        c.hspan(u_r0, u_r1, y, R["kuro"][3] if y == 6 else R["kuro"][2])
    c.rect(u_r0 + 5, 7, u_r1 - 5, 9, R["glass"][1])
    c.vspan((u_r0 + u_r1) // 2, 7, 9, R["kuro"][2])
    c.hspan(u_r0, u_r1, 10, R["kuro"][4])
    c.hspan(5, 7, 6, p_lt)
    c.hspan(4, 6, 7, R["kuro"][1])

    # Angular 45-degree rear hatch glass
    for dy, y in enumerate(range(8, 16)):
        ug = max(2, 6 - dy // 2)
        c.hspan(ug, 7, y, R["glass"][1])
        c.put(ug - 1, y, p_out)

    # Raked 3/4 windshield meeting clamshell pastel-mint 3/4 hood with zero gap
    for dy, y in enumerate(range(6, 16)):
        uw0 = u_r1 + 1 + max(0, y - 10)
        uw1 = u_r1 + 1 + min(6, dy) + max(0, y - 11)
        c.hspan(uw0, uw1, y, R["glass"][2] if dy < 4 else R["glass"][1])
        if y <= 11:
            c.put(uw1 + 1, y, R["kuro"][0])

    u_hood0 = u_r1 + 7
    c.hspan(u_hood0, L - 4, 11, p_out)
    for y in range(12, 17):
        u1 = L - (3 if y == 12 else 2)
        c.hspan(u_hood0 + max(0, y - 13), u1, y, p_hi if y == 16 else p_lt)
        c.put(u1 + 1, y, p_out)

    # Blacked-out wraparound cabin windows + diagonal mint C-pillar fin
    c.hspan(8, u_r1 + 1, 11, R["kuro"][0])
    for y in range(12, 17):
        dy = y - 11
        g1 = u_r1 + dy
        c.hspan(8 - dy // 2, g1, y, R["glass"][1] if y >= 14 else R["glass"][2])
        c.hspan(g1 + 1, g1 + 2, y, R["kuro"][1])  # Floating black A-pillar
    for dy, y in enumerate(range(11, 17)):
        c.hspan(9 + dy // 2, 11 + dy // 2, y, p_lt)
    c.rect(25, 12, 26, 16, R["kuro"][1])
    c.glass_glints(1, W - 2, 6, 16)
    c.rect(u_r1 + 3, 15, u_r1 + 4, 16, R["kuro"][2])

    for y in range(17, 25):
        if y == 17:
            col = p_lt
        elif y in (18, 19, 20):
            col = p_mid
        elif y in (21, 22):
            col = R["teal"][3]
        else:
            col = R["coolwhite"][4]
        c.hspan(1, L - 2, y, col)
        c.put(0, y, p_out)
        c.put(L - 1, y, p_out)
    c.hspan(2, L - 2, 25, R["steel"][2])
    for step in range(14):
        c.put(16 + step * 2, 21 - step // 3, p_lt)
    c.hspan(17, 18, 18, p_hi)
    c.hspan(30, 31, 18, p_hi)

    # Parametric Pixel LED front & rear bars
    c.rect(L - 4, 17, L - 1, 18, R["kuro"][0])
    c.put(L - 3, 17, R["glass"][6])
    c.put(L - 1, 17, R["white"][6])
    c.hspan(L - 3, L - 1, 22, R["glass"][5])

    c.rect(0, 16, 3, 18, R["kuro"][0])
    c.put(0, 17, R["red"][4])
    c.put(2, 17, R["red"][5])

    c.wheel(11, cy=24, size="std", rim_style="aero", cladding_col=R["coolwhite"][3])
    c.wheel(L - 11, cy=24, size="std", rim_style="aero", cladding_col=R["coolwhite"][3])
    return c.save("mo2k-c19-ev-mint-s")


# ---------------------------------------------------------------------------
# 7. mo2k-c19-hatch-red-s - Snappy crimson sporty city hatchback (facing left)
# ---------------------------------------------------------------------------
def gen_hatch_red() -> Path:
    L = 56
    c = CarCanvas(4, L, "left")
    c.cast_shadow(26)

    p_out = R["red"][0]
    p_dk = R["red"][1]
    p_mid = R["red"][2]
    p_lt = R["red"][3]
    p_roof = R["red"][4]
    p_hi = R["red"][5]

    # Glossy crimson 3/4 roof slab (y=5..10) + kicked-up black/red rear hot-hatch spoiler
    u_r0, u_r1 = 6, 36
    c.hspan(u_r0 + 1, u_r1 - 1, 5, p_out)
    for y in range(6, 10):
        c.hspan(u_r0, u_r1, y, p_hi if y == 6 else p_roof)
    c.hspan(u_r0 + 3, u_r1 - 3, 8, p_lt)
    c.hspan(u_r0, u_r1, 10, p_hi)
    c.hspan(2, 5, 4, R["kuro"][0])
    c.hspan(2, 6, 5, p_hi)
    c.hspan(3, 6, 6, R["kuro"][1])

    for dy, y in enumerate(range(7, 16)):
        ug = max(2, 5 - dy // 2)
        c.hspan(ug, 6, y, R["glass"][1])
        c.put(ug - 1, y, p_out)

    # Seamless 3/4 windshield flowing onto short sporty hatchback hood
    for dy, y in enumerate(range(6, 16)):
        uw0 = u_r1 + 1 + max(0, y - 10)
        uw1 = u_r1 + 1 + min(6, dy) + max(0, y - 11)
        c.hspan(uw0, uw1, y, R["glass"][2] if dy < 4 else R["glass"][1])
        if y <= 11:
            c.put(uw1 + 1, y, p_out)

    u_hood0 = u_r1 + 7
    c.hspan(u_hood0, L - 4, 11, p_out)
    for y in range(12, 17):
        u1 = L - (3 if y == 12 else 2)
        c.hspan(u_hood0 + max(0, y - 13), u1, y, p_hi if y in (12, 16) else p_roof)
        c.put(u1 + 1, y, p_out)

    # Swept-up sporty side windows + crimson C-pillar & A-pillar
    c.hspan(7, u_r1 + 1, 11, R["kuro"][1])
    for y in range(12, 17):
        dy = y - 11
        g0 = 8 + (16 - y) // 2
        g1 = u_r1 + dy
        c.hspan(g0, g1, y, R["glass"][1] if y >= 14 else R["glass"][2])
        c.hspan(5, g0 - 1, y, p_lt)
        c.hspan(g1 + 1, g1 + 2, y, p_roof)
    c.rect(23, 12, 24, 16, R["kuro"][1])
    c.glass_glints(1, W - 2, 6, 16)
    c.rect(u_r1 + 3, 15, u_r1 + 4, 16, R["kuro"][1])

    for y in range(17, 25):
        col = p_hi if y == 17 else (p_roof if y == 18 else (p_lt if y <= 21 else (p_mid if y == 22 else R["kuro"][1])))
        c.hspan(1, L - 2, y, col)
        c.put(0, y, p_out)
        c.put(L - 1, y, p_out)
    c.hspan(2, L - 2, 25, R["kuro"][0])

    for ud in (12, 24, u_r1 + 4):
        c.vspan(ud, 17, 22, p_dk)
    c.hspan(15, 16, 18, p_dk)
    c.hspan(27, 28, 18, p_dk)

    # Crisp headlamp + smoked housing LED rear taillight so it pops against crimson paint!
    c.rect(L - 3, 16, L - 1, 18, R["white"][6])
    c.put(L - 2, 18, R["yellow"][4])
    c.rect(L - 2, 20, L - 1, 23, R["kuro"][0])

    c.rect(0, 14, 2, 18, R["kuro"][0])
    c.put(0, 15, R["yellow"][4])
    c.put(1, 15, R["white"][6])
    c.hspan(0, 1, 16, R["red"][4])

    c.wheel(9, cy=24, size="std", rim_style="alloy")
    c.wheel(L - 10, cy=24, size="std", rim_style="alloy")
    return c.save("mo2k-c19-hatch-red-s")


# ---------------------------------------------------------------------------
# 8. mo2k-c19-kei-box-cream-s - Pastel-cream Korean tall kei box-car (Ray-style)
# ---------------------------------------------------------------------------
def gen_kei_box_cream() -> Path:
    L = 56
    c = CarCanvas(4, L, "right")
    c.cast_shadow(26)

    p_out = R["cream"][0]
    p_dk = R["cream"][1]
    p_mid = R["cream"][3]
    p_lt = R["cream"][4]
    p_roof = R["cream"][5]
    p_hi = R["cream"][6]

    # Extra-long flat wide 3/4 boxy roof deck (u=2..43, y=3..10 - 7px tall flat box top!)
    u_r0, u_r1 = 2, 43
    c.hspan(u_r0 + 1, u_r1 - 1, 3, p_out)
    for y in range(4, 10):
        c.hspan(u_r0, u_r1, y, p_hi if y in (4, 9) else p_roof)
        c.put(u_r0 - 1, y, p_out)
    c.hspan(u_r0 + 4, u_r1 - 4, 6, p_lt)
    c.hspan(u_r0 + 4, u_r1 - 4, 8, p_lt)
    c.hspan(u_r0, u_r1, 10, p_hi)

    # Upright boxy windshield seamlessly meeting short stubby hood at y=11!
    for dy, y in enumerate(range(4, 16)):
        uw0 = u_r1 + 1 + max(0, y - 10) // 2
        uw1 = u_r1 + 2 + min(4, dy // 2)
        c.hspan(uw0, uw1, y, R["glass"][2] if dy < 5 else R["glass"][1])
        if y <= 11:
            c.put(uw1 + 1, y, p_out)

    u_hood0 = u_r1 + 5
    c.hspan(u_hood0, L - 3, 11, p_out)
    for y in range(12, 17):
        c.hspan(u_hood0, L - 2, y, p_hi if y in (12, 16) else p_roof)
        c.put(L - 1, y, p_out)

    # Tall upright squared side windows + cream boxy pillars
    c.hspan(3, u_r1 + 1, 11, R["kuro"][1])
    for y in range(12, 17):
        u_ap = u_r1 + 2 + (y - 12) // 2
        c.hspan(3, u_ap, y, R["glass"][1] if y >= 14 else R["glass"][2])
        c.put(1, y, p_out)
        c.put(2, y, p_lt)
        c.hspan(u_ap, u_ap + 1, y, p_roof)
    c.rect(13, 11, 14, 16, p_roof)
    c.rect(28, 11, 29, 16, R["kuro"][1])
    c.vspan(39, 12, 16, R["kuro"][1])
    c.glass_glints(1, W - 2, 4, 16)
    c.rect(u_r1 + 2, 15, u_r1 + 3, 16, p_hi)

    # Tall flat lower box sides + Kia Ray sliding side door rail & seam
    for y in range(17, 26):
        col = p_hi if y == 17 else (p_roof if y <= 19 else (p_lt if y <= 22 else p_mid))
        c.hspan(1, L - 2, y, col)
        c.put(0, y, p_out)
        c.put(L - 1, y, p_out)
    c.hspan(2, L - 2, 26, p_out)

    c.hspan(3, 14, 18, R["kuro"][2])
    c.vspan(14, 17, 25, p_dk)
    c.vspan(28, 17, 25, p_dk)
    c.vspan(u_r1 + 2, 17, 25, p_dk)
    c.put(26, 19, R["kuro"][2])
    c.put(30, 19, R["kuro"][2])

    c.rect(L - 3, 16, L - 1, 18, R["white"][6])
    c.put(L - 2, 17, R["yellow"][4])
    c.rect(L - 2, 20, L - 1, 23, R["kuro"][1])
    c.vspan(1, 12, 17, R["red"][3])
    c.put(1, 14, R["white"][6])

    c.wheel(9, cy=25, size="small")
    c.wheel(L - 9, cy=25, size="small")
    return c.save("mo2k-c19-kei-box-cream-s")


# ---------------------------------------------------------------------------
# 9. mo2k-c19-coupe-yellow-s - Low-slung racing-yellow sports coupe + rear wing
# ---------------------------------------------------------------------------
def gen_coupe_yellow() -> Path:
    L = 60
    c = CarCanvas(2, L, "right")
    c.cast_shadow(26)

    p_out = R["yellow"][0]
    p_dk = R["yellow"][1]
    p_mid = R["yellow"][3]
    p_lt = R["yellow"][4]
    p_hi = R["yellow"][5]

    # Compact low-slung 2-door teardrop 3/4 roof deck (u=16..34, y=8..12)
    u_r0, u_r1 = 16, 34
    c.hspan(u_r0 + 1, u_r1 - 1, 7, p_out)
    for y in range(8, 12):
        c.hspan(u_r0, u_r1, y, p_hi if y == 8 else p_lt)
    c.hspan(u_r0 + 2, u_r1 - 2, 10, p_mid)
    c.hspan(u_r0, u_r1, 12, p_hi)

    # Fastback dark rear glass slope + sculpted rear deck + CARBON WING
    for dy, y in enumerate(range(8, 14)):
        ug0 = u_r0 - 1 - dy
        c.hspan(ug0, u_r0 - 1, y, R["glass"][0] if y >= 11 else R["glass"][1])
        c.put(ug0 - 1, y, p_out)
    c.hspan(3, u_r0 - 6, 13, p_out)
    for y in range(14, 18):
        c.hspan(2, u_r0 - 3, y, p_lt if y < 17 else p_hi)
        c.put(1, y, p_out)
    # Raised carbon-fiber rear wing on twin struts (u=1..6, y=10..14)
    c.hspan(1, 6, 10, R["kuro"][0])
    c.hspan(1, 5, 11, R["kuro"][3])
    c.vspan(3, 12, 13, R["kuro"][1])
    c.vspan(5, 12, 13, R["kuro"][1])

    # Deeply raked 3/4 sports windshield flowing seamlessly onto long vented 3/4 hood
    for dy, y in enumerate(range(8, 17)):
        uw0 = u_r1 + 1 + max(0, y - 12)
        uw1 = u_r1 + 1 + min(6, dy) + max(0, y - 13)
        c.hspan(uw0, uw1, y, R["glass"][1])
        if y <= 13:
            c.put(uw1 + 1, y, p_out)

    u_hood0 = u_r1 + 7
    c.hspan(u_hood0, L - 5, 13, p_out)
    for y in range(14, 18):
        u1 = L - (4 if y == 14 else (2 if y == 15 else 1))
        c.hspan(u_hood0 + max(0, y - 14), u1, y, p_hi if y in (14, 17) else p_lt)
        if u1 + 1 < L:
            c.put(u1 + 1, y, p_out)
    c.hspan(47, 51, 15, R["kuro"][1])

    # Sleek dark teardrop 2-door cabin glass + slanted yellow B/C & A pillars
    c.hspan(14, u_r1 + 1, 13, R["kuro"][0])
    for y in range(14, 18):
        dy = y - 13
        g0 = 15 - dy // 2
        g1 = u_r1 + dy
        c.hspan(g0, g1, y, R["glass"][0] if y >= 16 else R["glass"][1])
        c.hspan(g0 - 3, g0 - 1, y, p_lt)
        c.hspan(g1 + 1, g1 + 2, y, p_hi)
    c.vspan(21, 14, 17, R["kuro"][1])
    c.glass_glints(1, W - 2, 8, 17)
    c.rect(u_r1 + 3, 16, u_r1 + 4, 17, p_hi)

    for y in range(18, 25):
        col = p_hi if y == 18 else (p_lt if y <= 20 else (p_mid if y <= 23 else R["kuro"][1]))
        c.hspan(1, L - 2, y, col)
        c.put(0, y, p_out)
        c.put(L - 1, y, p_out)
    c.hspan(1, L - 1, 25, R["kuro"][0])

    # Side air intake scoop behind door
    c.vspan(21, 18, 23, p_dk)
    c.vspan(38, 18, 23, p_dk)
    c.rect(19, 19, 20, 22, R["kuro"][1])
    c.hspan(23, 24, 19, R["kuro"][1])

    c.hspan(L - 4, L - 1, 17, R["white"][6])
    c.put(L - 2, 18, R["glass"][6])
    c.rect(L - 3, 21, L - 1, 24, R["kuro"][0])
    c.rect(0, 16, 2, 18, R["red"][3])
    c.put(1, 17, R["red"][5])
    c.put(1, 24, R["steel"][5])

    c.wheel(12, cy=24, size="std", rim_style="sport")
    c.wheel(L - 12, cy=24, size="std", rim_style="sport")
    return c.save("mo2k-c19-coupe-yellow-s")


# ---------------------------------------------------------------------------
# 10. mo2k-c19-wagon-teal-s - Teal-blue modern station wagon (facing left)
# ---------------------------------------------------------------------------
def gen_wagon_teal() -> Path:
    L = 60
    c = CarCanvas(2, L, "left")
    c.cast_shadow(26)

    p_out = R["teal"][0]
    p_dk = R["teal"][1]
    p_mid = R["teal"][2]
    p_lt = R["teal"][3]
    p_roof = R["tile"][5]
    p_hi = R["teal"][5]

    # Elongated low-profile touring 3/4 roof deck stretching nearly to the rear (u=5..39, y=5..10)
    u_r0, u_r1 = 5, 39
    c.hspan(u_r0 + 1, u_r1 - 1, 5, p_out)
    for y in range(6, 10):
        c.hspan(u_r0, u_r1, y, R["teal"][4] if y in (7, 8) else p_roof)
    c.hspan(u_r0, u_r1, 10, p_hi)
    c.hspan(u_r0 + 2, u_r1 - 3, 5, R["steel"][5])
    c.hspan(u_r0 + 2, u_r1 - 3, 9, R["steel"][6])

    for dy, y in enumerate(range(6, 16)):
        ug = max(2, 5 - dy // 3)
        c.hspan(ug, 5, y, R["glass"][1])
        c.put(ug - 1, y, p_out)

    # Seamless 3/4 windshield flowing onto long sculpted touring hood
    for dy, y in enumerate(range(6, 16)):
        uw0 = u_r1 + 1 + max(0, y - 10)
        uw1 = u_r1 + 1 + min(6, dy) + max(0, y - 11)
        c.hspan(uw0, uw1, y, R["glass"][2] if dy < 4 else R["glass"][1])
        if y <= 11:
            c.put(uw1 + 1, y, p_out)

    u_hood0 = u_r1 + 7
    c.hspan(u_hood0, L - 4, 11, p_out)
    for y in range(12, 17):
        u1 = L - (3 if y == 12 else 2)
        c.hspan(u_hood0 + max(0, y - 13), u1, y, p_hi if y == 16 else R["teal"][4])
        c.put(u1 + 1, y, p_out)
    c.hspan(u_hood0 + 2, L - 5, 14, p_lt)

    # Signature 3-window elongated station wagon greenhouse + body D & A pillars
    c.hspan(6, u_r1 + 1, 11, R["steel"][5])
    for y in range(12, 17):
        dy = y - 11
        g0 = 6 + (16 - y) // 3
        g1 = u_r1 + dy
        c.hspan(g0, g1, y, R["glass"][1] if y >= 14 else R["glass"][2])
        c.hspan(4, g0 - 1, y, p_lt)
        c.hspan(g1 + 1, g1 + 2, y, R["teal"][4])
    c.rect(17, 12, 18, 16, R["kuro"][1])
    c.rect(29, 12, 30, 16, R["kuro"][1])
    c.glass_glints(1, W - 2, 6, 16)
    c.rect(u_r1 + 3, 15, u_r1 + 4, 16, p_hi)

    for y in range(17, 25):
        col = p_hi if y == 17 else (R["teal"][4] if y == 18 else (p_lt if y <= 21 else (p_mid if y <= 23 else p_dk)))
        c.hspan(1, L - 2, y, col)
        c.put(0, y, p_out)
        c.put(L - 1, y, p_out)
    c.hspan(2, L - 2, 25, p_out)
    c.hspan(16, L - 16, 23, R["steel"][5])

    for ud in (17, 29, u_r1 + 4):
        c.vspan(ud, 17, 22, p_dk)
    c.hspan(20, 21, 18, R["steel"][6])
    c.hspan(32, 33, 18, R["steel"][6])

    c.rect(L - 3, 16, L - 1, 18, R["white"][6])
    c.put(L - 2, 18, R["orange"][4])
    c.rect(L - 2, 20, L - 1, 23, R["kuro"][1])
    c.rect(0, 15, 2, 18, R["red"][3])
    c.put(1, 15, R["red"][4])
    c.put(2, 17, R["white"][5])

    c.wheel(11, cy=24, size="std", rim_style="alloy")
    c.wheel(L - 12, cy=24, size="std", rim_style="alloy")
    return c.save("mo2k-c19-wagon-teal-s")


ITEMS = [
    ("mo2k-c19-sedan-white-s", "White Sedan ->", gen_sedan_white),
    ("mo2k-c19-sedan-black-s", "Black Exec Sedan ->", gen_sedan_black),
    ("mo2k-c19-sedan-navy-s", "<- Navy Family Sedan", gen_sedan_navy),
    ("mo2k-c19-suv-silver-s", "Silver Compact SUV ->", gen_suv_silver),
    ("mo2k-c19-suv-olive-s", "Olive Off-Road SUV ->", gen_suv_olive),
    ("mo2k-c19-ev-mint-s", "Mint EV Crossover ->", gen_ev_mint),
    ("mo2k-c19-hatch-red-s", "<- Red Hatchback", gen_hatch_red),
    ("mo2k-c19-kei-box-cream-s", "Cream Ray Kei Box ->", gen_kei_box_cream),
    ("mo2k-c19-coupe-yellow-s", "Yellow Sports Coupe ->", gen_coupe_yellow),
    ("mo2k-c19-wagon-teal-s", "<- Teal Station Wagon", gen_wagon_teal),
]


def build_preview_4x(saved: list[tuple[str, str, Path]]) -> Path:
    cols = 2
    rows = (len(saved) + cols - 1) // cols
    cell_w, cell_h = 310, 196
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c19_b01 (car-side 4x2 = 64x32 px, 4x QA Preview, fable-city locked)",
        fill=(252, 250, 244, 255),
        font=font,
    )

    for idx, (item_id, subtitle, path) in enumerate(saved):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h
        cx1 = cx0 + cell_w - 12
        cy1 = cy0 + cell_h - 12

        draw.rectangle([cx0, cy0, cx1, cy1], fill=(42, 40, 56, 255), outline=(87, 90, 108, 255), width=1)

        spr = Image.open(path).convert("RGBA")
        up = spr.resize((spr.width * 4, spr.height * 4), Image.Resampling.NEAREST)

        sx = cx0 + (cell_w - 12 - up.width) // 2
        sy = cy0 + 10
        for by in range(0, up.height, 8):
            for bx in range(0, up.width, 8):
                chk = (58, 56, 72, 255) if ((bx // 8 + by // 8) % 2 == 0) else (50, 48, 64, 255)
                draw.rectangle(
                    [sx + bx, sy + by, min(sx + up.width - 1, sx + bx + 7), min(sy + up.height - 1, sy + by + 7)],
                    fill=chk,
                )

        sheet.alpha_composite(up, (sx, sy))
        bbox = spr.getbbox()
        bw = (bbox[2] - bbox[0]) if bbox else 0
        draw.text((cx0 + 10, cy1 - 34), item_id, fill=(252, 250, 244, 255), font=font)
        draw.text(
            (cx0 + 10, cy1 - 18),
            f"{subtitle} | {spr.width}x{spr.height}px (bbox w={bw}px)",
            fill=(168, 174, 176, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    saved: list[tuple[str, str, Path]] = []
    for item_id, subtitle, fn in ITEMS:
        out = fn()
        saved.append((item_id, subtitle, out))
        print(f"Generated {out.relative_to(REPO_ROOT)}")
    prev = build_preview_4x(saved)
    print(f"Generated {prev.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
