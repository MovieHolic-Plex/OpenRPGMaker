#!/usr/bin/env python3
"""Remove the 10 direct-IP character chips from Wizarding1..4.png, wizardingCharsets.json, and wizardingSpaceSpec.json
while preserving sheet count (5) and exact (sheet, index) positions of all 25 surviving generic characters.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
CHARSETS_JSON = ROOT / "src" / "assets" / "wizardingCharsets.json"
SPACESPEC_JSON = ROOT / "src" / "assets" / "wizardingSpaceSpec.json"
CHARPNG_DIR = ROOT / "public" / "assets" / "generated" / "charsets"

RETIRED_CHAR_IDS = {
    "wz-chr-elder-wandmaker",
    "wz-chr-potions-master",
    "wz-chr-student-gryffindor",
    "wz-chr-student-slytherin",
    "wz-chr-student-ravenclaw",
    "wz-chr-student-hufflepuff",
    "wz-chr-quidditch-gryffindor",
    "wz-chr-quidditch-slytherin",
    "wz-chr-quidditch-ravenclaw",
    "wz-chr-quidditch-hufflepuff",
}

SPACE_NAME_SANITIZE = {
    "다이애건 앨리 지팡이 가게": "마법 상점가 지팡이 가게",
    "허니듀크 지하 창고": "마법 과자점 지하 창고",
    "퀴디치 선수 터널·경기장": "비행 경기장·터널",
}

CHAR_NAME_SANITIZE = {
    "허니듀크 포장 작업자": "마법 과자점 포장 작업자",
}


def main() -> None:
    doc = json.loads(CHARSETS_JSON.read_text(encoding="utf-8"))
    chars = doc.get("characters") or []

    # Locate slots to erase from Wizarding1..5.png (keep idempotent if re-run!)
    known_slots = {
        "wz-chr-elder-wandmaker": (1, 0),
        "wz-chr-potions-master": (1, 2),
        "wz-chr-student-gryffindor": (1, 5),
        "wz-chr-student-slytherin": (1, 6),
        "wz-chr-student-ravenclaw": (1, 7),
        "wz-chr-student-hufflepuff": (2, 0),
        "wz-chr-quidditch-gryffindor": (3, 6),
        "wz-chr-quidditch-slytherin": (3, 7),
        "wz-chr-quidditch-ravenclaw": (4, 0),
        "wz-chr-quidditch-hufflepuff": (4, 1),
    }
    for c in chars:
        if c["id"] in RETIRED_CHAR_IDS:
            known_slots[c["id"]] = (int(c["sheet"]), int(c["index"]))

    sheets_touched: set[int] = set()
    by_sheet: dict[int, list[int]] = {}
    for _cid, (sh, idx) in sorted(known_slots.items()):
        by_sheet.setdefault(sh, []).append(idx)

    blank_cell = Image.new("RGBA", (72, 128), (0, 0, 0, 0))
    for sh, indices in sorted(by_sheet.items()):
        png_path = CHARPNG_DIR / f"Wizarding{sh}.png"
        im = Image.open(png_path).convert("RGBA")
        for idx in indices:
            x0 = (idx % 4) * 72
            y0 = (idx // 4) * 128
            im.paste(blank_cell, (x0, y0))
        tmp = png_path.with_name(f".{png_path.name}.tmp-{os.getpid()}")
        im.save(tmp, format="PNG", optimize=True)
        os.replace(tmp, png_path)
        sheets_touched.add(sh)

    kept_chars = []
    for c in chars:
        if c["id"] in RETIRED_CHAR_IDS:
            continue
        c2 = dict(c)
        if c2.get("name") in CHAR_NAME_SANITIZE:
            c2["name"] = CHAR_NAME_SANITIZE[c2["name"]]
        if c2.get("spaceName") in SPACE_NAME_SANITIZE:
            c2["spaceName"] = SPACE_NAME_SANITIZE[c2["spaceName"]]
        kept_chars.append(c2)

    out_doc = {
        "version": doc.get("version", 1),
        "sheets": 5,
        "characters": kept_chars,
    }
    CHARSETS_JSON.write_text(json.dumps(out_doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # Clean wizardingSpaceSpec.json npcs arrays
    sp_doc = json.loads(SPACESPEC_JSON.read_text(encoding="utf-8"))
    removed_npc_refs = 0
    for _sp_id, sp in (sp_doc.get("spaces") or {}).items():
        if isinstance(sp, dict) and isinstance(sp.get("npcs"), list):
            before = len(sp["npcs"])
            new_npcs = []
            for n in sp["npcs"]:
                if isinstance(n, dict) and n.get("id") in RETIRED_CHAR_IDS:
                    continue
                n2 = dict(n) if isinstance(n, dict) else n
                if isinstance(n2, dict) and n2.get("name") in CHAR_NAME_SANITIZE:
                    n2["name"] = CHAR_NAME_SANITIZE[n2["name"]]
                new_npcs.append(n2)
            sp["npcs"] = new_npcs
            removed_npc_refs += before - len(new_npcs)
    SPACESPEC_JSON.write_text(json.dumps(sp_doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    print(
        f"[clean_ip_charsets] sheets_erased={sorted(sheets_touched)} "
        f"kept_characters={len(kept_chars)} removed_space_npc_refs={removed_npc_refs}"
    )


if __name__ == "__main__":
    main()
