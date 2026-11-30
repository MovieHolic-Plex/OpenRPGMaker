# Region and world visual authoring

Task16 owns the geography canvases. It does not replace the compiler
contract in `spatial-geography-compiler.md`, the shared shell/stage, or
catalog publication.

## Public modules

- `src/editor/panels/spatialRegionsTab.ts`
- `src/editor/panels/spatialWorldsTab.ts`
- Geography-only helpers: `spatialGeographyDraft.ts`,
  `spatialGeographyGeometry.ts`, `spatialGeographyCommands.ts`,
  `spatialGeographyCanvas.ts`, `spatialGeographyInspector.ts`,
  `spatialGeographyRaster.ts`, `spatialGeographyTools.ts`
- Styles: `src/styles/database/spatial-geography.css` (Database Studio
  tokens only; cream wash on the board, no new theme)

This worktree wires `renderSpatialRegionsCanvas` /
`renderSpatialWorldsCanvas` and geography chrome into `spatialStage.ts`,
imports `spatial-geography.css` from `src/styles/index.css`, and uses
`openSpatialDestination` for child drill so `setSpatialTab` does not
drop breadcrumbs. `bindSpatialAuthoringControllerFactory` stays the
database.ts binding.

## Regions gallery contract (2026-09-22)

The regions tab no longer seeds the six terrain-vocabulary dummies from
`REGION_CATALOG` (lake-country, deep-forest, harbor-coast, snow-frontier,
high-pass, ancient-ruins) as read-only "default" cards. They had no live
design, no linked map and no editable surface, so they only hid real
content. Default region cards are now only the completed-map references
from `REGION_REFERENCES` (읽기 전용 완성 맵 사례), followed by authored
`library.regions` designs and village-preset settlement recipes.

The tab shares the places-tab list-first layout. `spatialShell.ts` treats
`regions` like `places` for the gallery: purpose strip, region library
controls (`spatialRegionLibraryControls.ts` — style/origin/type/search
filters over `spatialRegionClassification.ts`), classification badges,
and a right stage that stays collapsed until 「속성」 is toggled. Region
reference cards render real map thumbnails through the place-card thumb
path (`spatialGallery.ts` routes `regionReferenceId` cards to
`renderPlaceCardThumb`). Empty-state copy points at 「추가」, 마을 설계서
and the default references. Editing an authored region still opens the
geography canvas/inspector; `REGION_CATALOG` itself remains as the
compiler/seed vocabulary for `buildSpatialCatalogLibrary` and tests.

## Settlement regions (2026-09-12)

Villages are regions, not places. `villagePresets` records surface as
`regionKind: "settlement"` cards in the regions gallery; `villageTemplates`
(house shapes) stay in places. The legacy `villages` database route selects the
regions tab with `regionKindFilter: "settlement"` and mounts the old
`renderVillageTab` inside a `.spatial-legacy-host` on the regions stage; the
canonical regions rail clears both. A preset card's inspector exposes
「정주지 지역 만들기」 (`createSettlementRegion`), which writes a real
`RegionDesign` with `settlement { presetId, seed }` into
`library.regions`. The region inspector shows the source preset and an editable
seed. Preview and compile both stamp the actual village — see
[the compiler contract](spatial-geography-compiler.md#settlement-regions-2026-09-12).

Legacy projects without a `spatialAuthoring` document cannot create
geography: `upsertGeography` would silently no-op, so 「추가」 and
「정주지 지역 만들기」 bail early via `spatialDocumentPresent` and
surface an activation-required message. The stage toolbar now exposes a
「공간 설계 활성화」 action on exactly those projects — `domainChrome` in
`spatialStage.ts` overlays `activate` on every spatial tab (not just
regions/worlds) while the document is missing, wiring it to
`activateSpatialDocument`, which calls `store.activateSpatialAuthoring()`
and guards re-entry through `geographyChromeState.activating`. Activation
errors are project-scoped: a failure message is cleared once a canonical
document exists, and the overlay surfaces it on whichever tab the user is
viewing. The store
still enforces remote persistence, a clean working copy and legacy-baseline
conversion; the button only surfaces that path instead of leaving the
message dead-ended. Browser QA for this surface needs a canonical project;
when the dev DB lacks the spatial CAS
migration (`migration-required` on publish), seed a converted project
through the `__OPRN_E2E_PROJECT__` dev hook — build it with
`convertLegacySpatialSnapshot(serialize(project))`, never by editing raw
JSON by hand.

## Catalog read-only rendering (2026-09-12)

Region/world gallery cards without a library draft render from the shipped
catalog, not from an empty stage: `catalogRegionDesign` / `catalogWorldDesign`
in `catalogSeed.ts` rebuild the `RegionDesign`/`WorldDesign` from
`geographyCatalog.ts`, and the canvas/inspector show read-only facts plus a
「추가」 hint. Preview stays disabled until `hasAuthoringDraft()`.

Two traps fixed while wiring thumbnails:

- **Catalog materials are not compiler materials.** The catalog reuses the
  space-catalog slot names (`groundAlt`, `cliff`, `path`) but
  `geographyTerrain` only knows the world-chipset vocabulary (ground/water +
  `WORLD_TERRAIN_BLOCKS` keys). `catalogSeed` translates via
  `WORLD_TERRAIN_MATERIAL` (`groundAlt→forest`, `cliff→mountain`, `path→dirt`)
  so every shipped region compiles for preview.
- **Private atlases live in the preview clone only.** `geographyTerrain` can
  retarget a map to a `world_structures_*` atlas that exists only inside the
  cloned preview project. `renderGeographyThumb` therefore resolves
  `map.tilesetId` against `preview.project`, not the live project — otherwise
  the card silently falls back.

## Authoring rules

Edits go through the project-scoped detached draft. Preview and apply
are explicit. Undo/redo are controller methods. There are no live store
writes from the canvas and no reconstructed draft handles.

- Source cards patch the reusable library. Placed cards patch the frozen
  occurrence snapshot only.
- Region children and route vertices are integer overview coordinates.
  Child-local ports stay on the child design/map.
- Region routes are authored orthogonal polylines. Endpoints must match
  the positioned children. An invalid move or route is rejected before
  apply; it does not erase obstacles.
- Occurrence delete/refresh first try `externalConnections: "reject"`.
  When the preview rejects with `external-connection`, the request is
  armed as `geographyChromeState.pendingExternal` and the 「확인」 button
  retries once with `remove` — the failure is never a dead end. The
  `SpatialOperationError` code reaches the UI through `detail` on the
  controller result (`src/editor/spatial/actions.ts`).
- World connections have no path-point field. The canvas draws the
  compiler's horizontal-then-vertical crossing from the two child
  positions. Entry is an explicit selector, not containment.
- Terrain paint clones the project, runs `geographyTerrain` plus
  `paintGeographyRoute` (bridges/stairs/dirt), then `drawMapTileLayers`
  on the real World/private structure atlas. The live project is not
  mutated. Unsupported materials reject.
- Opening a child uses `setDatabaseActiveTab` then `patchSpatialSession`
  with an explicit breadcrumb. `setSpatialTab` is not used for drill-down
  because it clears Back state. `restoreGeographyParent` pops the session
  and restores the database tab. Unit tests prove session/database routing;
  they do not fabricate a places canvas. Parent still needs `spatialStage`
  Back to call `restoreGeographyParent`; `setDatabaseActiveTab` currently
  calls `setSpatialTab`.
- Placed child moves update occurrence x/y only through
  `findOccurrenceChildId` / `parentSlot`. Shared sources do not alias siblings.
- Invalid route/structure paint returns a typed preview error. Failed
  terrain (unsupported material, mountain primitive) has no map. Failed
  routes keep terrain only, never a partial bridge. Unknown errors still
  throw. Chromium proof loads `renderGeographyRaster` through Vite.

## Fixtures

`test/support/spatialGeographyRecipes.ts` remains the task10 contract
set. The six region recipes and two worlds are selectable in unit tests.
They are not the task18 catalog or task19 published samples.

## Proof & Completed Map References

- Focused geography action/UI tests live in `test/spatialGeographyActions.test.ts`.
- The small-village preset exposes saved exterior candidates, 2+ storey facade counts, clustering, and reference dimensions in the settlement design studio; object inspectors author `exteriorStories` separately from interior spaces. Settlement preset cards open their design via 「마을 설계서 편집」 at full stage width, and 「지역 목록으로」 returns to the canonical region gallery.
- **Completed map references (`src/project/regionReferences.ts`):** The regions gallery displays curated read-only **완성 맵 사례** cards (walled settlement, forest/river villages, harbor/coastal towns, etc.) backed by `REGION_REFERENCES` and bundled snapshots under `public/assets/region-references/`. These are immutable reference catalogs rather than procedural `RegionDesign` presets or live occurrences, and can be linked or copied into authored maps through the standard geography controller.
