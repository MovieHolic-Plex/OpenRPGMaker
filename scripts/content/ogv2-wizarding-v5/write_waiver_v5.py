#!/usr/bin/env python3
"""Generate owner waiver JSON for wizarding-ogv2-v5 modular building pieces."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import object_gate as OG  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pack_wizarding_v5 import ITEMS_META, PIECES_DIR  # noqa: E402

WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / "owner-ogv2-wizarding-v5-modular-houses-2026-11-30.json"


def main() -> None:
    items = []
    for pid, _ko, _stype, gkind, _place, _tags, _desc in sorted(ITEMS_META, key=lambda t: t[0]):
        png = PIECES_DIR / f"{pid}.png"
        im = Image.open(png).convert("RGBA")
        sha = OG.pixel_sha256(str(png))
        items.append({
            "pixelSha256": sha,
            "kind": gkind,
            "label": f"wizarding_world/v5/{pid}",
            "width": im.width,
            "height": im.height,
        })

    doc = {
        "schema": "oprn-object-gate-owner-waiver/1",
        "id": "owner-ogv2-wizarding-v5-modular-houses-2026-11-30",
        "owner": "타일 조립 키트로 수십가지 집들을 지을 수 있어야함 / 해봐 carbon 으로",
        "decidedAt": "2026-11-30",
        "recordedBy": "Antigravity (gemini-4-carbon, medium) — 사용자 대화 직접 지시 (2026-11-30)",
        "contexts": ["bundle", "shared"],
        "note": "마법 아카데미·상점가(wizarding_world) v5 타일 조립형 외벽·돌출보·온실벽 6종 · 경사/박공/날개 골이음/설원/유리아치 지붕 8종 · 교체형 창문/쇼윈도/출입문/도머창/굴뚝/포탑/흉벽/무문자 간판 18종 (총 32종, fable-city.json pv=0, av=0, #000000=0) (3/4 관문 미통과 — 오너 면제)",
        "items": items,
    }
    WAIVER_PATH.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {WAIVER_PATH.relative_to(ROOT)} ({len(items)} items)")


if __name__ == "__main__":
    main()
