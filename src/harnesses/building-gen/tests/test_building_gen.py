"""Unit & integration tests for the unified building-gen harness (parts, combine, vqa, pack, legacy alias)."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

GEN_DIR = Path(__file__).resolve().parents[1]
if str(GEN_DIR) not in sys.path:
    sys.path.insert(0, str(GEN_DIR))

import cli  # noqa: E402
import combine  # noqa: E402
import pack  # noqa: E402
import vqa  # noqa: E402


class BuildingGenTests(unittest.TestCase):
    def test_parts_catalog_covers_all_four_biomes(self) -> None:
        entries = combine.list_parts_catalog()
        themes = {e["theme"] for e in entries}
        self.assertEqual(themes, set(combine.THEMES))
        self.assertGreaterEqual(len(entries), 90)
        for e in entries:
            self.assertGreater(e["widthPx"], 0)
            self.assertGreater(e["heightPx"], 0)
            self.assertEqual(e["widthPx"] % 16, 0)
            self.assertEqual(e["heightPx"] % 16, 0)

    def test_combine_plan_240_unique_and_balanced(self) -> None:
        plan = combine.plan_blueprints(count=240, seed=42, mode="mixed", verify_structure=True)
        self.assertEqual(plan["planned"], 240)
        self.assertEqual(set(plan["byTheme"].keys()), set(combine.THEMES))
        self.assertEqual(len(plan["byGroup"]), 8)
        self.assertEqual(plan["bySource"]["baseline-64"], 64)
        self.assertEqual(plan["bySource"]["combinator"], 176)
        sigs = [b["signature"] for b in plan["blueprints"]]
        self.assertEqual(len(sigs), len(set(sigs)))

    def test_generated_small_batch_covers_all_groups_and_passes_all_gates(self) -> None:
        plan = combine.plan_blueprints(count=16, seed=7, mode="generated", verify_structure=True)
        self.assertEqual(plan["planned"], 16)
        # Group-first round-robin ensures all 8 groups appear even in a 16-building batch
        self.assertEqual(len(plan["byGroup"]), 8)

        with tempfile.TemporaryDirectory(prefix="bg-test-") as tmp:
            out_dir = Path(tmp) / "build"
            summary = combine.build_blueprints(
                plan["blueprints"],
                out_dir,
                write_backdrop=True,
                write_sheets=True,
                quiet=True,
            )
            self.assertEqual(summary["total"], 16)
            self.assertEqual(summary["passed"], 16)
            self.assertEqual(summary["failTotal"], 0)
            self.assertEqual(summary["warnTotal"], 0)
            self.assertEqual(summary["pxBadTotal"], 0)

            ver = combine.verify_build_dir(out_dir)
            self.assertTrue(ver["ok"], ver["errors"])
            self.assertEqual(ver["verified"], 16)

            html_path = vqa.render_vqa_html(out_dir)
            self.assertTrue(html_path.exists())
            html_text = html_path.read_text(encoding="utf-8")
            self.assertIn("data:image/png;base64,", html_text)
            self.assertIn("16/16 PASS", html_text)

            pack_dir = Path(tmp) / "pack"
            pack_res = pack.compile_store_pack(
                out_dir,
                pack_dir,
                pack_id="bg-test-16",
                title="Test 16 Pack",
            )
            self.assertEqual(pack_res["buildings"], 16)
            self.assertGreater(pack_res["tiles"], 0)

            manifest = json.loads((pack_dir / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["schema"], "oprn-store-pack/1")
            self.assertEqual(manifest["kind"], "tileset")
            ts = manifest["content"]["tilesets"]["ts_bg-test-16"]
            self.assertEqual(len(ts["structureKits"]), 16)
            # Every building kit has at least one walkable door tile recorded in tileMeta
            door_tiles = [m for m in ts["tileMeta"] if "door" in m.get("tags", [])]
            self.assertEqual(len(door_tiles), 16)

            for blob in manifest["blobs"]:
                bpath = pack_dir / "blobs" / f"{blob['sha256']}.png"
                self.assertTrue(bpath.exists())
                raw = bpath.read_bytes()
                self.assertEqual(len(raw), blob["bytes"])
                self.assertEqual(hashlib.sha256(raw).hexdigest(), blob["sha256"])

    def test_cli_entrypoints_and_legacy_passthrough(self) -> None:
        self.assertEqual(cli.main(["parts", "list", "--theme", "desert-oasis"]), 0)
        self.assertEqual(cli.main(["combine", "catalog", "--group", "SNOW"]), 0)
        # Legacy building-kit subcommand pass-through
        self.assertEqual(cli.main(["validate", "fantasy-kingdom"]), 0)


if __name__ == "__main__":
    unittest.main()
