# Editor Workflows

Use this index to find the right topic page before changing editor-facing behavior. The old monolithic page was split for agent readability.

## Topic pages

- **[editor-pre-edit-routing.md](editor-pre-edit-routing.md)** — Read first. Pre-edit routing (editor UI mode, map canvas, tile palette, event/database/resource routing) and agent cautions.
- **[editor-event-authoring.md](editor-event-authoring.md)** — Event authoring, scene cards, view levels, event pages, move routes, conditions, and page preview/flow.
- **[editor-database.md](editor-database.md)** — Database editor: tabs, record views, battle database records, utility records, references, common-event command editing, and record mutation.
- **[editor-workflows-misc.md](editor-workflows-misc.md)** — Other editor workflows: map/event search, audio test, help modal, themed dungeons, resource manager, village pipeline, AI chat panel, AI proposals, and tool exposure.
- **[editor-validation.md](editor-validation.md)** — Validation expectations: openwiki:verify, Playwright evidence, and focused test guidance.
- **[editor-interior-room-harness.md](editor-interior-room-harness.md)** — Interior Room Session Harness (villager-room-v1): start session, advance build per layer, evaluate, and self-repair loop.
- **[editor-event-commands.md](editor-event-commands.md)** — Event command forms/previews (shop, inn, craft shop, choices, storage chest `openChest`, cutscene/horror/puzzle tools).

- **[editor-genre-packs.md](editor-genre-packs.md)** — Shared-schema genre-pack registry, welcome starter mapping, vocabulary, and readiness contracts.

## Quick routing

- **map** / tile / canvas: editor-pre-edit-routing.md (map canvas, tile placement, brush, autotile) + editor-workflows-misc.md (dungeons, village)
- **event** / command / trigger / page: editor-event-authoring.md + editor-event-commands.md
- **database** / record / item / actor / enemy / class: editor-database.md
- **resource** / tileset / asset: editor-pre-edit-routing.md (resource manager section) + editor-workflows-misc.md
- **src/editor** module ownership: each topic page names the owning source files.

## For AI agents

Before editing editor code, read the topic page that matches your change area, then inspect the named source files. Keep authored project data and runtime session data separate.
