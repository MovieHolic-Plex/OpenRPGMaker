"""Modular Architectural Part & Multi-Topology Compound Gates (P1-P6, C1-C4).

Synthesizes rules from:
  - `building-kit` (`r7/r8` gable_front + ^ valley seam, 16px horizontal seam, top-left lighting)
  - `beodeul-massing` (zero interior ink wallpaper, staggered courses, distinct mA/mB bays)
  - `object-gen-v2` (locked genre palette pv=0, binary alpha av=0, #000000=0)
  - `kitTier.ts` (`large`: 72..149, `xlarge`: >=150) & Monumental 2-Storey Portal + Breezeway contracts
"""
from __future__ import annotations

import dataclasses
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .palette import TILE_SIZE, LoadedPalette, luminance_map, pixel_sha256, verify_part_image

VALID_PART_ROLES = frozenset({
    "roof_left",
    "roof_mid",
    "roof_right",
    "gable_front",
    "gable_slope",
    "gable_valley",
    "wall_left",
    "wall_mid",
    "wall_right",
    "band_left",
    "band_mid",
    "band_right",
    "window",
    "portal",
    "grand_portal",
    "canopy_portal",
    "arcade_bay",
    "piloti_bay",
    "skybridge",
    "terrace_stair",
    "crown",
    "tower_top",
    "tower_shaft",
    "tower_base",
    "wall_fence",
    "prop_addon",
    "deck_corner",
    "deck_edge",
    "deck_fill",
    "mansard_left",
    "mansard_mid",
    "mansard_right",
    "porch_left",
    "porch_mid",
    "porch_right",
    "porch_column",
    "chimney_topdown",
    "dormer_34",
})

CANONICAL_TOPOLOGIES = frozenset({
    "courtyard_u",
    "skybridge_twin",
    "asymmetric_tower_l",
    "cruciform_portico",
    "terrace_acropolis",
    "canopy_annex",
    "arcade_hall",
    "cloister_quad",
})


@dataclasses.dataclass(frozen=True)
class KitGateSummary:
    ok: bool
    parts_checked: int
    compounds_checked: int
    errors: tuple[str, ...]
    warnings: tuple[str, ...]


def verify_part_role_rules(
    part_def: dict[str, Any],
    png_path: Path,
    palette: LoadedPalette,
) -> list[str]:
    pid = str(part_def["id"])
    role = str(part_def.get("role", "prop_addon"))
    errs: list[str] = []
    if role not in VALID_PART_ROLES:
        errs.append(f"{pid}: unknown part role '{role}'")

    rep = verify_part_image(
        png_path,
        palette,
        max_interior_dark0_ratio=float(part_def.get("maxInteriorDark0", 0.28)),
    )
    if not rep.ok:
        errs.extend(f"{pid}: {e}" for e in rep.errors)
        return errs

    im = Image.open(png_path).convert("RGBA")
    arr = np.asarray(im)
    h, w, _ = arr.shape
    tw, th = w // TILE_SIZE, h // TILE_SIZE
    alpha = arr[:, :, 3]
    lum = luminance_map(arr)

    if "w" in part_def and int(part_def["w"]) != tw:
        errs.append(f"{pid}: declared w={part_def['w']} != actual {tw} tiles")
    if "h" in part_def and int(part_def["h"]) != th:
        errs.append(f"{pid}: declared h={part_def['h']} != actual {th} tiles")

    # P3: Horizontal repeatable seam continuity on *_mid parts (0 alpha cracks between repeated bays)
    if role in ("roof_mid", "wall_mid", "band_mid", "mansard_mid", "porch_mid", "deck_fill"):
        left_op = alpha[:, 0] == 255
        right_op = alpha[:, w - 1] == 255
        mismatch_rows = int((left_op != right_op).sum())
        if mismatch_rows > 1:
            errs.append(f"{pid} ({role}): left/right alpha seam mismatch on {mismatch_rows} rows (causes cracks when repeated)")

    # P3b: Vertical repeatable seam continuity on gable_slope (0 alpha cracks when stretched N rows in Y)
    if role == "gable_slope":
        top_op = alpha[0, :] == 255
        bot_op = alpha[h - 1, :] == 255
        v_mismatch = int((top_op != bot_op).sum())
        if v_mismatch > 1:
            errs.append(f"{pid} (gable_slope): top/bottom alpha seam mismatch on {v_mismatch} cols (causes cracks when stacked)")

    # P9: Top-down chimney flue well check (`□` lighter rim enclosing `■` dark flue hole)
    if role == "chimney_topdown":
        cap_h = min(h, 12)
        cap_op = alpha[:cap_h, :] == 255
        if int(cap_op.sum()) < 16:
            errs.append(f"{pid} (chimney_topdown): missing top cap pixels in upper 12px")
        else:
            cap_lums = lum[:cap_h, :][cap_op]
            if float(cap_lums.min()) > 50.0 or float(cap_lums.max()) < 95.0:
                errs.append(
                    f"{pid} (chimney_topdown): top cap must show both 2D rim (maxL>=95) and dark flue hole (minL<=50), "
                    f"got minL={float(cap_lums.min()):.1f}, maxL={float(cap_lums.max()):.1f}"
                )

    # P4: Receding gable_valley (`^` join) & top-left slope lighting
    if role == "gable_valley":
        corner = min(6, w // 4, h // 3)
        if corner >= 3:
            tl_trans = float((alpha[:corner, :corner] == 0).mean())
            tr_trans = float((alpha[:corner, w - corner :] == 0).mean())
            if tl_trans < 0.65 or tr_trans < 0.65:
                errs.append(
                    f"{pid} (gable_valley): top corners must stay transparent above '^' valley line (tl={tl_trans:.2f}, tr={tr_trans:.2f})"
                )
    if role in ("gable_slope", "gable_valley"):
        mid = w // 2
        l_mask = alpha[:, : max(1, mid - 2)] == 255
        r_mask = alpha[:, min(w - 1, mid + 2) :] == 255
        if int(l_mask.sum()) > 20 and int(r_mask.sum()) > 20:
            l_mean = float(lum[:, : max(1, mid - 2)][l_mask].mean())
            r_mean = float(lum[:, min(w - 1, mid + 2) :][r_mask].mean())
            if l_mean < r_mean + 2.5:
                errs.append(
                    f"{pid} ({role}): 3/4 top-left lighting violated (left slope L={l_mean:.1f} must exceed right slope L={r_mean:.1f} + 2.5)"
                )

    # P5: Monumental Portal minimum scale
    if role == "portal" and (tw < 3 or th < 2):
        errs.append(f"{pid} (portal): must be >= 3x2 tiles (got {tw}x{th})")
    if role in ("grand_portal", "canopy_portal") and (tw < 4 or th < 3):
        errs.append(f"{pid} ({role}): monumental portal must be >= 4x3 tiles (got {tw}x{th})")

    # P6: Skybridge & Piloti walkable ground channel
    if role == "skybridge":
        bot_trans = int((alpha[h - 1, :] == 0).sum())
        if bot_trans < 24:
            errs.append(f"{pid} (skybridge): bottom row needs >=24px transparent ground breezeway (got {bot_trans}px)")
    if role == "piloti_bay":
        bot_trans = int((alpha[h - 1, :] == 0).sum())
        if bot_trans < 16:
            errs.append(f"{pid} (piloti_bay): bottom row needs >=16px transparent inter-column opening (got {bot_trans}px)")

    # P7: True 3/4 Oblique Radial (`radial_34`) & Pavilion (`pavilion_34`) Projection Gate
    #     - `radial_34` (Ref 1 cylindrical battlement / conical spire / dome):
    #       Horizontal circles project to deep 3/4 ellipses (`ry/rx >= 0.45`, target `0.62~0.75`),
    #       and `tower_top` crowns/spires must overhang their shaft (`w_crown - w_shaft >= 8px`).
    #     - `pavilion_34` (Ref 2 square/octagonal pavilion watchtower roof & belfry cupola):
    #       Left & right roof rims must expose vertical side-eave spans (`>= 8px`, not 1px 0-deg triangle corners),
    #       and the roof must overhang the shaft/lantern below (`w_roof - w_shaft >= 8px`).
    proj = part_def.get("projection")
    if proj == "radial_34":
        min_sag = int(part_def.get("minEllipseSagPx", 10))
        min_ratio = float(part_def.get("minEllipseRatio", 0.42))
        cols_ok = [x for x in range(w) if (alpha[:, x] == 255).any()]
        if len(cols_ok) >= 16:
            xl, xr = cols_ok[0], cols_ok[-1]
            xc = (xl + xr) // 2
            rx = max(8.0, (xr - xl) * 0.5)
            y_bot_l = int(np.where(alpha[:, xl] == 255)[0][-1])
            y_bot_r = int(np.where(alpha[:, xr] == 255)[0][-1])
            y_bot_c = int(np.where(alpha[:, xc] == 255)[0][-1])
            bot_sag = y_bot_c - max(y_bot_l, y_bot_r)

            # Check blue-slate roof skirt sag if upper conical/domed roof is present
            rgb = arr[:, :, :3].astype(np.int32)
            roof_h = max(16, int(h * 0.88))
            blue_dom = (alpha[:roof_h, :] == 255) & (rgb[:roof_h, :, 2] > rgb[:roof_h, :, 0] + 18)
            eave_cols = [x for x in range(w) if blue_dom[:, x].any()]
            eave_sag = 0
            if len(eave_cols) >= 16:
                exl, exr = eave_cols[0], eave_cols[-1]
                exc = (exl + exr) // 2
                # Measure from widest equator row (`y_eq`) to deepest front lip (`ey_c`)
                row_widths = [int(blue_dom[ry, :].sum()) for ry in range(roof_h)]
                max_rw = max(row_widths)
                eq_rows = [ry for ry, rw in enumerate(row_widths) if rw >= max_rw - 2]
                y_eq = int(sum(eq_rows) // len(eq_rows)) if eq_rows else int(np.where(blue_dom[:, exl])[0][-1])
                c_band = np.where(blue_dom[:, max(0, exc - 3) : min(w, exc + 4)])[0]
                ey_c = int(c_band.max()) if c_band.size > 0 else y_eq
                eave_sag = ey_c - y_eq

            # Also support open cylindrical stone battlement crowns (`tower_top` without blue slate):
            # measure top ellipse height from north parapet top (`y_top_c`) to widest parapet equator (`y_eq_op`) * 2
            top_battlement_b = 0
            if role == "tower_top" and eave_sag < min_sag:
                row_op_w = [int((alpha[ry, :] == 255).sum()) for ry in range(min(h, int(h * 0.78)))]
                max_ow = max(row_op_w) if row_op_w else 0
                eq_op = [ry for ry, rw in enumerate(row_op_w) if rw >= max_ow - 2]
                if eq_op:
                    y_top_all = int(np.where(alpha == 255)[0][0])
                    top_battlement_b = int(round((sum(eq_op) / len(eq_op)) - y_top_all))

            best_sag = max(bot_sag, eave_sag, top_battlement_b)
            req_px = max(min_sag, int(math.floor(rx * min_ratio)))
            if best_sag < req_px:
                errs.append(
                    f"{pid} (radial_34): shallow elevation detected — needs >={req_px}px 3/4 ellipse depth "
                    f"(ry/rx>={min_ratio:.2f}; got bot={bot_sag}px, eave={eave_sag}px, battlement={top_battlement_b}px)"
                )

            if role == "tower_top" and bool(part_def.get("requireOverhang", True)):
                w_crown = xr - xl + 1
                bot_cols = [x for x in range(w) if alpha[h - 2, x] == 255]
                w_shaft = (bot_cols[-1] - bot_cols[0] + 1) if bot_cols else w_crown
                if w_crown - w_shaft < 8:
                    errs.append(
                        f"{pid} (radial_34 tower_top): crown/spire must overhang shaft by >=8px total (>=4px/side), "
                        f"got crown={w_crown}px vs shaft={w_shaft}px"
                    )
    elif proj == "pavilion_34":
        # Check left/right vertical side-eave span & overhang over lower shaft
        upper_h = max(16, int(h * 0.65))
        u_cols = [x for x in range(w) if (alpha[:upper_h, x] == 255).any()]
        if len(u_cols) >= 16:
            uxl, uxr = u_cols[0], u_cols[-1]
            l_span = int((alpha[:upper_h, min(w - 1, uxl + 1)] == 255).sum())
            r_span = int((alpha[:upper_h, max(0, uxr - 1)] == 255).sum())
            min_side_span = int(part_def.get("minSideEavePx", 8))
            if min(l_span, r_span) < min_side_span:
                errs.append(
                    f"{pid} (pavilion_34): 0-deg triangle roof detected — left/right side eaves need >={min_side_span}px "
                    f"vertical span in 3/4 oblique view (got L={l_span}px, R={r_span}px)"
                )
            if bool(part_def.get("requireOverhang", True)):
                w_roof = uxr - uxl + 1
                shaft_y = min(h - 3, max(upper_h, int(h * 0.78)))
                s_cols = [x for x in range(w) if alpha[shaft_y, x] == 255]
                w_shaft = (s_cols[-1] - s_cols[0] + 1) if s_cols else w_roof
                if w_roof - w_shaft < 8:
                    errs.append(
                        f"{pid} (pavilion_34): roof must overhang shaft by >=8px total (>=4px/side), "
                        f"got roof={w_roof}px vs shaft={w_shaft}px"
                    )
    elif proj == "hip_34":
        # Beodeul canonical 3/4 hip roof end (`roof_left` / `roof_right`):
        # Outer edge must expose a long vertical side-eave span (`>= 20px`) bounding the West/East side roof triangle,
        # NOT a 0-deg front trapezoid (`／───＼`) with a 1px corner!
        edge_x = 0 if role == "roof_left" else (w - 1)
        side_span = int((alpha[:, edge_x] == 255).sum())
        min_hip_span = int(part_def.get("minSideEavePx", 20))
        if side_span < min_hip_span:
            errs.append(
                f"{pid} (hip_34 {role}): 0-deg front trapezoid roof detected — outer side eave needs >={min_hip_span}px "
                f"vertical span to expose the 3/4 side roof facet (got {side_span}px)"
            )

    # P8: Ground-Contact Plinth & Shadow Anchoring (`grounded: true` 1F bases, portals, terraces, arcades)
    #     Prevents pale ungrounded walls (`botLum > 95`) from floating/washing out over stone plazas or turf!
    if bool(part_def.get("grounded", False)):
        bot_band = alpha[max(0, h - 2) : h, :] == 255
        if int(bot_band.sum()) < 8:
            errs.append(f"{pid} (grounded): bottom 2px band has <8 opaque contact pixels")
        else:
            bot_lum = float(lum[max(0, h - 2) : h, :][bot_band].mean())
            max_bot_lum = float(part_def.get("maxGroundLum", 95.0))
            if bot_lum > max_bot_lum:
                errs.append(
                    f"{pid} (grounded): washed-out floating base (bottom 2px mean L={bot_lum:.1f} > {max_bot_lum:.1f}; "
                    f"add dark stone plinth & contact shadow)"
                )

    # P10: Full-height Foreground Porch Column (`porch_column`) — forbids severed/chopped 1x2 floor stumps!
    if role == "porch_column":
        if th < 3:
            errs.append(f"{pid} (porch_column): must span >=3 tiles vertically across wall + porch deck (got {tw}x{th})")
        # Find longest unbroken vertical opaque shaft column across x
        best_run = 0
        has_gap = False
        for x in range(w):
            ys = np.where(alpha[:, x] == 255)[0]
            if ys.size == 0:
                continue
            span = int(ys[-1] - ys[0] + 1)
            if int(ys.size) == span and span > best_run:
                best_run = span
            elif span >= 24 and int(ys.size) < span:
                has_gap = True
        min_shaft_px = int(part_def.get("minShaftPx", 38))
        if best_run < min_shaft_px:
            errs.append(
                f"{pid} (porch_column): broken or stubby column shaft — needs >={min_shaft_px}px continuous vertical opaque run "
                f"(got {best_run}px, gap={has_gap})"
            )

    return errs


def verify_parts_collection(
    parts: list[dict[str, Any]],
    parts_dir: Path,
    palette: LoadedPalette,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    by_role: dict[str, list[tuple[str, str]]] = {}

    for pdef in parts:
        pid = str(pdef["id"])
        png = parts_dir / str(pdef.get("file") or f"{pid}.png")
        if not png.is_file():
            errors.append(f"{pid}: missing part PNG {png}")
            continue
        errors.extend(verify_part_role_rules(pdef, png, palette))
        role = str(pdef.get("role", "prop_addon"))
        sha = pixel_sha256(Image.open(png))
        by_role.setdefault(role, []).append((pid, sha))

    # Ensure mA / mB variants of roof_mid or wall_mid are genuinely distinct
    for role in ("roof_mid", "wall_mid"):
        entries = by_role.get(role, [])
        if len(entries) >= 2:
            shas = {s for _, s in entries}
            if len(shas) < len(entries):
                errors.append(f"duplicate identical sprites registered under {role}: {[i for i, _ in entries]}")

    has_big_portal = any(r in by_role for r in ("grand_portal", "canopy_portal", "portal"))
    if not has_big_portal:
        warnings.append("kit has no portal/grand_portal/canopy_portal part")

    return errors, warnings
