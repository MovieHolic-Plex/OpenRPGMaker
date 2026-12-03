"""Command-line entry point for object-gen-v2."""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

from .pack import build_store_pack
from .palette import URBAN_SCALE_CLASSES, load_palette, verify_sprite
from .sheet import build_contact_sheets, build_gallery_html
from .terrain import (
    collect_liquid_sequence_inputs,
    manifest_liquid_map,
    verify_liquid_sequence_64,
    verify_shared_seam_64,
    verify_vqa_receipts,
)


def _collect_1x_pngs(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    return sorted(p for p in target.glob("*.png") if not p.stem.endswith("-x4"))


def cmd_verify(args: argparse.Namespace) -> int:
    allowed = load_palette(args.palette) if args.palette else None
    pngs = _collect_1x_pngs(Path(args.path))
    if not pngs:
        print(f"No 1x PNGs found under {args.path}", file=sys.stderr)
        return 1

    failed = 0
    rows = []
    max_dl = args.max_oklab_dl if args.max_oklab_dl is not None else (20.0 if args.terrain else None)
    max_adj = args.max_adj_dl if args.max_adj_dl is not None else (3.2 if args.terrain else None)
    for p in pngs:
        rep = verify_sprite(
            p,
            allowed,
            forbid_pure_black=args.no_pure_black or args.terrain,
            max_oklab_dl=max_dl,
            max_adj_dl=max_adj,
            urban_class=args.urban_class,
        )
        rows.append(rep)
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            failed += 1
        err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
        print(
            f"[{status}] {p.name:36s} {rep.width:3d}x{rep.height:<3d} "
            f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"sha={rep.pixel_sha256[:12]}{err_s}"
        )
    print(f"Summary: {len(rows) - failed}/{len(rows)} PASS")
    return 1 if failed else 0


def cmd_sheet(args: argparse.Namespace) -> int:
    pngs = _collect_1x_pngs(Path(args.path))
    if not pngs:
        print(f"No 1x PNGs found under {args.path}", file=sys.stderr)
        return 1
    out = Path(args.out)
    sheets = build_contact_sheets(pngs, out, per_sheet=args.per_sheet, cols=args.cols)
    for s in sheets:
        print(f"Wrote QA sheet: {s}")
    if args.html:
        before_map: dict[str, Path] = {}
        if args.before_dir:
            bdir = Path(args.before_dir)
            for p in pngs:
                cand = bdir / p.name
                if cand.exists():
                    before_map[p.stem] = cand
        html_path = build_gallery_html(pngs, out / "gallery.html", title=args.title, before_map=before_map)
        print(f"Wrote HTML gallery: {html_path}")
    return 0


def cmd_pack(args: argparse.Namespace) -> int:
    out = build_store_pack(
        args.spec,
        args.out,
        tiles_per_row=args.tiles_per_row,
        palette_override=args.palette,
    )
    print(f"Packed oprn-store-pack/1 -> {out}")
    return 0


def cmd_init_batch(args: argparse.Namespace) -> int:
    root = Path(args.dir)
    (root / "pieces").mkdir(parents=True, exist_ok=True)
    spec_path = root / "spec.json"
    if spec_path.exists() and not args.force:
        print(f"Refusing to overwrite existing {spec_path} (pass --force)", file=sys.stderr)
        return 1
    raw_pal = Path(args.palette)
    if raw_pal.is_absolute():
        stored_palette = str(raw_pal)
    else:
        cwd_cand = Path.cwd() / raw_pal
        pkg_cand = Path(__file__).resolve().parents[1] / raw_pal
        pal_abs = cwd_cand.resolve() if cwd_cand.exists() or not pkg_cand.exists() else pkg_cand.resolve()
        stored_palette = os.path.relpath(pal_abs, root.resolve()).replace("\\", "/")
    spec = {
        "packId": root.name,
        "title": args.title or root.name,
        "summary": f"Carbon Medium 1-pass 3/4 objects ({root.name})",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": stored_palette,
        "piecesDir": "pieces",
        "items": [],
    }
    spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Initialized batch -> {root}")
    return 0


def cmd_verify_terrain(args: argparse.Namespace) -> int:
    for opt_name, opt_val in (
        ("--max-oklab-dl", args.max_oklab_dl),
        ("--max-adj-dl", args.max_adj_dl),
        ("--max-seam-ratio", args.max_seam_ratio),
        ("--min-vqa-score", args.min_vqa_score),
    ):
        if opt_val is not None and not math.isfinite(float(opt_val)):
            print(f"{opt_name} must be finite, got {opt_val!r}", file=sys.stderr)
            return 1

    allowed = load_palette(args.palette) if args.palette else None
    pngs = _collect_1x_pngs(Path(args.path))
    if not pngs:
        print(f"No 1x PNGs found under {args.path}", file=sys.stderr)
        return 1

    liquid_by_master = manifest_liquid_map(args.manifest) if args.manifest else {}

    failed = 0
    for p in pngs:
        is_liq = bool(args.liquid) or liquid_by_master.get(p.resolve(), False)
        rep = verify_shared_seam_64(
            p,
            allowed,
            is_liquid=is_liq,
            max_oklab_dl=args.max_oklab_dl,
            max_adj_dl=args.max_adj_dl,
            max_seam_ratio=args.max_seam_ratio,
        )
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            failed += 1
        err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
        print(
            f"[{status}] {p.name:40s} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
            f"seam={rep.subcell_seam_ratio:4.2f} b00_dL={rep.b00_body_l_diff:4.2f} "
            f"gradR={rep.b00_body_grad_ratio:4.2f} sub={rep.distinct_subcells:2d}{err_s}"
        )

    target_p = Path(args.path)
    seq_map, seq_input_errs = collect_liquid_sequence_inputs(
        pngs,
        manifest_path=args.manifest,
        force_liquid=bool(args.liquid),
        target_dir=target_p if target_p.is_dir() else None,
    )
    for sid, err_msg in seq_input_errs:
        failed += 1
        print(f"[SEQ-FAIL] {sid:38s} {err_msg}")
    for sid, seq_paths in seq_map.items():
        srep = verify_liquid_sequence_64(seq_paths, series_id=sid)
        s_status = "SEQ-PASS" if srep.ok else "SEQ-FAIL"
        if not srep.ok:
            failed += 1
        s_err = f" | {'; '.join(srep.errors)}" if srep.errors else ""
        print(
            f"[{s_status}] {sid:38s} nf={srep.frames:2d} step={srep.mean_step_dl:4.2f} "
            f"wrapR={srep.loop_wrap_ratio:4.2f} in/bd={srep.inner_border_motion_ratio:4.2f} "
            f"subR={srep.subcell_motion_ratio:4.2f} flowD={srep.max_flow_delta}{s_err}"
        )

    if args.require_vqa:
        if not args.manifest:
            print("--require-vqa requires --manifest <manifest.json>", file=sys.stderr)
            return 1
        vqa_ok, vqa_errs = verify_vqa_receipts(
            args.manifest,
            args.require_vqa,
            min_score=args.min_vqa_score,
            selected_masters=pngs,
            require_master_digests=True,
        )
        if not vqa_ok:
            for e in vqa_errs:
                print(f"[VQA-FAIL] {e}", file=sys.stderr)
            failed += len(vqa_errs)
        else:
            print(f"[VQA-PASS] Verified SHA-bound Carbon 4 Medium adversarial VQA receipts: {args.require_vqa}")

    print(f"Terrain Summary: {len(pngs)} master piece(s), errors={failed}")
    return 1 if failed else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="object-gen-v2", description="Carbon Medium 1-pass 3/4 pixel-art toolkit")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ver = sub.add_parser("verify", help="Verify 1x PNGs against locked palette & binary alpha")
    p_ver.add_argument("path", help="Directory of 1x PNGs or a single PNG file")
    p_ver.add_argument("--palette", help="Locked palette .json or .pal file")
    p_ver.add_argument("--no-pure-black", action="store_true", help="Fail if any #000000 pixel is present")
    p_ver.add_argument("--terrain", action="store_true", help="Apply walkable terrain low-contrast defaults (max_oklab_dl=20, max_adj_dl=3.2, no pure black)")
    p_ver.add_argument("--max-oklab-dl", type=float, help="Max allowed OKLab lightness span (0..100); use <=20.0 for terrains/floors")
    p_ver.add_argument("--max-adj-dl", type=float, help="Max allowed mean adjacent-pixel OKLab |dL|; use <=3.2 for terrains/floors")
    p_ver.add_argument(
        "--urban-class",
        choices=sorted(URBAN_SCALE_CLASSES),
        help="Enforce canonical city vehicle/tree tile footprint (e.g. car-side=4x2, car-nose=2x3, truck-side=5x2, tree-boulevard=3x4)",
    )
    p_ver.set_defaults(func=cmd_verify)

    p_vt = sub.add_parser("verify-terrain", help="Verify 64x64 shared-seam terrains/liquids + Carbon 4 Medium adversarial VQA receipts")
    p_vt.add_argument("path", help="Directory of 64x64 master PNGs or a single PNG")
    p_vt.add_argument("--palette", help="Locked palette .json or .pal file")
    p_vt.add_argument("--liquid", action="store_true", help="Treat all targets as animated liquids (allow glowing magma/water specular contrast)")
    p_vt.add_argument("--max-oklab-dl", type=float, default=20.0)
    p_vt.add_argument("--max-adj-dl", type=float, default=3.2)
    p_vt.add_argument("--max-seam-ratio", type=float, default=1.35)
    p_vt.add_argument("--manifest", help="Batch terrain manifest JSON (required with --require-vqa)")
    p_vt.add_argument("--require-vqa", help="Path to SHA-bound Carbon 4 Medium adversarial VQA report JSON")
    p_vt.add_argument("--min-vqa-score", type=float, default=8.0)
    p_vt.set_defaults(func=cmd_verify_terrain)

    p_sh = sub.add_parser("sheet", help="Build 4x QA contact sheet PNGs (+ optional HTML gallery)")
    p_sh.add_argument("path", help="Directory of 1x PNGs")
    p_sh.add_argument("--out", required=True, help="Output directory")
    p_sh.add_argument("--per-sheet", type=int, default=20)
    p_sh.add_argument("--cols", type=int, default=5)
    p_sh.add_argument("--html", action="store_true", help="Also emit gallery.html")
    p_sh.add_argument("--before-dir", help="Optional folder of before 1x PNGs matching filenames")
    p_sh.add_argument("--title", default="object-gen-v2 QA Gallery")
    p_sh.set_defaults(func=cmd_sheet)

    p_pk = sub.add_parser("pack", help="Compile spec.json + verified PNGs into oprn-store-pack/1")
    p_pk.add_argument("spec", help="Path to batch spec.json")
    p_pk.add_argument("--out", required=True, help="Output pack folder")
    p_pk.add_argument("--tiles-per-row", type=int, default=16)
    p_pk.add_argument("--palette", help="Override palette path")
    p_pk.set_defaults(func=cmd_pack)

    p_init = sub.add_parser("init-batch", help="Scaffold a new batch folder with spec.json")
    p_init.add_argument("dir", help="Batch directory to create")
    p_init.add_argument("--palette", default="palettes/fable-city.json")
    p_init.add_argument("--title")
    p_init.add_argument("--force", action="store_true")
    p_init.set_defaults(func=cmd_init_batch)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
