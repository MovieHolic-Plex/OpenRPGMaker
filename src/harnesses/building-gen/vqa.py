#!/usr/bin/env python3
"""Visual QA sheet generator for building-gen combined building batches."""
from __future__ import annotations

import base64
import html
import json
from pathlib import Path
from typing import Any

from PIL import Image

import combine


def render_vqa_html(
    build_dir: str | Path,
    out_html: str | Path | None = None,
    *,
    scale: int = 2,
    max_cards: int = 240,
) -> Path:
    """Generate a self-contained HTML inspection gallery for a `combine build` directory."""
    bdir = Path(build_dir).resolve()
    rep_path = bdir / "report.json"
    if not rep_path.exists():
        raise FileNotFoundError(f"report.json not found in {bdir}")
    rows: list[dict[str, Any]] = json.loads(rep_path.read_text(encoding="utf-8"))[:max_cards]

    cards_html: list[str] = []
    groups = sorted({str(r.get("group", "")) for r in rows})
    themes = sorted({str(r.get("theme", "")) for r in rows})
    passed = sum(1 for r in rows if r.get("ok"))

    for r in rows:
        bid = r["id"]
        src_path = combine._resolve_build_file(bdir, r.get("png") or r.get("png1x"), f"{bid}_1x.png")
        if not src_path.exists():
            continue
        b64 = base64.b64encode(src_path.read_bytes()).decode("ascii")
        ok = bool(r.get("ok"))
        badge_cls = "ok" if ok else "bad"
        badge_txt = "PASS" if ok else "FAIL"
        sha = str(r.get("sha256", ""))[:8]
        dims = f"{r.get('width', '?')}×{r.get('height', '?')}t"
        cards_html.append(
            f'<div class="card" data-group="{html.escape(str(r.get("group", "")))}" '
            f'data-theme="{html.escape(str(r.get("theme", "")))}">'
            f'<div class="head"><span class="num">#{int(r.get("num") or 0):03d}</span>'
            f'<span class="grp">{html.escape(str(r.get("group", "")))}</span>'
            f'<span class="st {badge_cls}">{badge_txt}</span></div>'
            f'<div class="stage"><img src="data:image/png;base64,{b64}" alt="{html.escape(bid)}"/></div>'
            f'<div class="title">{html.escape(str(r.get("title", bid)))}</div>'
            f'<div class="meta">{html.escape(str(r.get("theme", "")))} · {dims} · '
            f'sha:{sha} · pv:{r.get("off_pal", 0)} av:{r.get("semi", 0)} blk:{r.get("blk", 0)} h:{r.get("holes", 0)}</div>'
            f"</div>"
        )

    filter_btns = ['<button class="fbtn active" onclick="filterGroup(\'ALL\', this)">ALL (' + str(len(rows)) + ")</button>"]
    for g in groups:
        cnt = sum(1 for r in rows if r.get("group") == g)
        filter_btns.append(
            f'<button class="fbtn" onclick="filterGroup(\'{html.escape(g)}\', this)">{html.escape(g)} ({cnt})</button>'
        )

    doc = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<title>building-gen VQA Sheet — {html.escape(bdir.name)}</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 20px; background: #14171f; color: #e6ecf5; font-family: system-ui, -apple-system, sans-serif; }}
  .top {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 16px; }}
  h1 {{ margin: 0; font-size: 18px; }}
  .kpi {{ font-size: 13px; color: #9aa7bd; }}
  .filters {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 16px; }}
  .fbtn {{ background: #202634; color: #c8d2e3; border: 1px solid #343d52; border-radius: 999px; padding: 5px 12px; font-size: 12px; cursor: pointer; }}
  .fbtn.active {{ background: #3b82f6; color: #fff; border-color: #3b82f6; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; }}
  .card {{ background: #1c212d; border: 1px solid #2d3548; border-radius: 10px; padding: 10px; display: flex; flex-direction: column; gap: 6px; }}
  .head {{ display: flex; align-items: center; gap: 6px; font-size: 11px; }}
  .num {{ font-family: monospace; color: #8fa0bc; }}
  .grp {{ background: #283044; color: #b9c7df; padding: 2px 6px; border-radius: 4px; font-weight: 600; }}
  .st {{ margin-left: auto; padding: 2px 7px; border-radius: 999px; font-weight: 700; font-size: 10px; }}
  .st.ok {{ background: #166534; color: #bbf7d0; }}
  .st.bad {{ background: #7f1d1d; color: #fecaca; }}
  .stage {{ background: #12151c; border-radius: 6px; padding: 8px; display: flex; justify-content: center; align-items: flex-end; min-height: 140px; overflow: hidden; }}
  .stage img {{ image-rendering: pixelated; max-width: 100%; height: auto; }}
  .title {{ font-size: 12.5px; font-weight: 600; line-height: 1.3; }}
  .meta {{ font-size: 10.5px; font-family: monospace; color: #8c99b0; }}
</style>
</head>
<body>
  <div class="top">
    <h1>building-gen VQA Sheet — {html.escape(bdir.name)}</h1>
    <div class="kpi">{passed}/{len(rows)} PASS · themes: {html.escape(", ".join(themes))}</div>
  </div>
  <div class="filters">{"".join(filter_btns)}</div>
  <div class="grid">{"".join(cards_html)}</div>
  <script>
    function filterGroup(g, btn) {{
      document.querySelectorAll('.fbtn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.querySelectorAll('.card').forEach(c => {{
        c.style.display = (g === 'ALL' || c.dataset.group === g) ? '' : 'none';
      }});
    }}
  </script>
</body>
</html>
"""
    target = Path(out_html).resolve() if out_html else (bdir / "vqa_sheet.html")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc, encoding="utf-8")
    return target
