# Pokémon character casting — browser Allow / Deny (`pokemon-character-casting`)

> **공개 저장소 제외 안내 (2026-10-09):** 닌텐도 원작 걷기 그림을 판형으로 사용하므로 `scripts/oss/publicSet.mjs`와 `.gitignore`로 공개 저장소에서 제외되어 있다. 아래의 독립 포터블 폴더(harness/pokemon-like-characters/)와 시드·판형 데이터(harness-data/pokemon-character-casting/, references/)는 내부 체크아웃의 로컬 사본에서만 사용한다.

`src/harnesses/pokemon-character-casting/` owns the reusable human selection harness for monster-collect NPC walking sprites: producer, review server, SQLite decisions, live approval checks, and approved output. It delegates native import/check/preview/review/gate/build to `pokemon-character-motion` without modifying its implementation hashes. CLI and standalone review UI exist; editor workshop UI and assistant tools are `false` in the manifest.

## Portable standalone harness

For editor-independent character work on internal checkouts, use the standalone directory harness/pokemon-like-characters/ (`node cli.mjs doctor|templates|prepare|new|render|queue|serve|status|verify|export`). It runs with Node 24 + Python 3.10+/Pillow without Vite, editor storage, or npm runtime dependencies, keeps its own approval store (`.data/` or `--data`), and exports engine-neutral 48×128 PNG, 4-direction GIF (16×32 frames @ 130ms), provenance, and human receipt. Verify portability with `node tests/verify.mjs` and UI with `node tests/browser.mjs --data <store>` (using disposable SQLite copies only).

## Legacy editor adapter CLI & store

```bash
npm run harness -- pokemon-character-casting prepare
npm run harness -- pokemon-character-casting prepare-cast
npm run harness -- pokemon-character-casting prepare-theme-cast
npm run harness -- pokemon-character-casting queue --bundle <folder>
npm run harness -- pokemon-character-casting serve --host 0.0.0.0 --port 18316
npm run harness -- pokemon-character-casting status
npm run harness -- pokemon-character-casting build --id <approved-candidate-id> --out /absolute/local-output
```

- **Durable store**: `~/.local/share/oprn/pokemon-character-casting/` (`--data /absolute/path` for isolation). `casting.sqlite` owns candidates and append-only decisions; `receipts/<seq>.json` binds each browser action to a package SHA. Never write synthetic QA votes to the production store.
- **Review UI**: http://mdc-server:18316/ (`?wave=full-cast-v1`, `?wave=theme-cast-v1`, `?candidate=<id>`). No CLI Allow/Deny stage exists; agents and supervisors must never fabricate browser votes or call the production decision API.

## Candidate authoring & wave strategies

- **Template edits (current user-directed strategy)**: Use an existing role-appropriate walking sprite as a template, preserving working gait/feet geometry while editing head, clothing, and accessories (`template.py`, `render-template.py`). Template packages hash `template.png` and `changes.png`, verified against replay by `verify_bundle.py`. Diversity policy v2 allows shared bodies only for replay-verified derivatives against a pinned reference (emitting a shared-body warning) while still blocking undeclared clones and identical outputs.
- **16-role collection (`prepare-cast` → `full-cast-v1`)**: `author-cast-wave.py` + `prepare-cast.mjs` cover all 16 seed roles (192 walking poses), preserving feet/leg geometry and atomically publishing `data/waves/full-cast-v1.json`. Role IDs allow `[a-z0-9_-]`.
- **Theme townsfolk & trainers (`prepare-theme-cast` → `theme-cast-v1`)**: `author-theme-cast.py` + `prepare-theme-cast.mjs` add 9 separate desert/snow/coast role IDs (`THEME_ROLES`, `editorPlacement: null`) without withdrawing existing collections or touching prior decisions.
- **Independent grid authoring & distinct-body adoption**: `render-authored.py` renders explicit 12×(16×32) palette grids without tracing; `prepare` activates the 6-source distinct-body wave while preserving independently queued collections (`activateWave`). Withdrawn candidates are recorded in `candidate_lifecycle` without inserting fake human Denies and cannot be Allowed/built.

## Human review & shipping gate

- **Review controls**: Native 1×/4× GIF playback (pause/resume, 4-frame step), 12-pose atlas, map mockup, original/modified/change-mask triptychs. Allow requires explicit observation checks (same-origin JSON POST + session cookie/CSRF); Deny requires a correction note and revokes build/download permission. One current Allow per role (new Allow supersedes prior selection).
- **Package freshness**: Package checksum binds source PNG/GIF, context, origin, recipe, native source/final/provenance/prompt/preview, and native implementation hashes. Any pixel/order/provenance/code change invalidates prior approval.
- **Shared registration (`scripts/content/register-pokemon-character-motion.mjs`)**: Grandfather-matches existing published role hashes; any new or changed walking role requires `selection.humanReview.dataDir` with a live current Allow bound to that package SHA. Explicit user-authorized campaign integration (e.g., `scripts/content/prepare-npc-wayfinding.mjs` / `pack-template-npc-cast.py` with `source: explicit-user-message`) never fabricates browser Allows. Walking selection never approves battle portraits.
- **Focused verification**: `node src/harnesses/pokemon-character-casting/node/verify.mjs --out /absolute/evidence` and `verify-distinct.mjs` test UI and output on disposable copied stores only.
