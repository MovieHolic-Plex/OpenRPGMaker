// 조수 v2 실내 빌더 — LLM 이 직접 설계한 spec.layout 을 검증하고 손 도트 실내 도구(build_hand_interior_room)로 그대로 깐다.
// 자동 견본 복사(roomTemplates · furnishRooms · vignettes · buildTier · buildTierAroundLayout · fillBare · dressEmptyRooms)는
// 2026-12-02 오너 지시로 완전히 배제했다 — spec.layout 없이 들어온 실내는 거절한다.
import type { Project } from "@/project/types";
import type { PlaceBuilder, PlaceSpec } from "../../shared/types";
import { HAND_INTERIOR_SPECS, HAND_INTERIOR_TILESET_ID, roomSpecOf } from "@/editor/handInterior/builder";
import { ensureInteriorTileset } from "@/editor/tools/handInteriorTools";
import { preloadBundledTilesetDefinitions } from "@/project/defaults/defaultAssets";
import { tierTableOf } from "@/editor/handInterior/tierPlan";
import { buildFromLayout, hasLayout } from "./interiorLayoutBuild";
import { LAYOUT_FORMAT, LAYOUT_FORMAT_REGIONS, LAYOUT_GRID_RULES } from "../interiorLayout";
import { effectiveSpec, gameInteriorTable, interiorTilesetFor } from "../interiorCatalog";
import { type InteriorState, interiorTilesetOf } from "./interiorKind";
import type { TierState } from "./interiorTier";
import { exteriorLook } from "./interiorExterior";
import { TIER_MIN_ROOMS } from "../doorHouse";
import { knownWordCount } from "../unknownWords";
import { askedPlaceTarget } from "../placeTarget";
import { placeStyleOf } from "../placeStyles";

const LAYOUT_ONLY_HOUSE_STYLES = new Set(["wizarding", "steampunk", "cyberpunk"]);

export const INTERIOR_CARD = `[Interior interior] make_place({type:"interior", name, style?, layout}) — inns, taverns, shops, libraries, studies, jails, chapels, forges, guild halls, modern/themed rooms.
- ★ Mandatory direct cell layout (automatic room-template copying is disabled): ALWAYS call find_pieces({style:"<style>", tags:[…]}) first to inspect that chipset's real floors, walls, categories and Korean/English object descriptions, then pass spec.layout to make_place and refine with review_layout. (Do NOT call find_pieces without style for non-fantasy themes, or you will get fantasy v5 ids. NEVER call read_tileset_reference or stamp_layer_block for spec.layout interiors — they waste turns and corrupt hand-interior walls!)
- ★ Architectural form & 4-way entrances: DO NOT default to a flat 4-corner rectangular box (ㅁ) with a single 1-cell south hole! Shape outer_wall into an L, T, U, stepped wing, or recessed foyer (6–10 vertices) with stub:true alcoves where fitting; place entrance on whichever outer_wall side (south, west, east, or north, width 1..2) fits the building's floorplan best, and add secondary outer doors (wall:"outer") for back/terrace exits if natural. Avoid cloning identical hero/wall pieces (bookcases, sideboards, desks, fireplaces) twice in one room — vary furniture pieces from find_pieces.
- ★ Custom cell layout: put one cell layout in spec.layout — map size, the landmark, the outer wall ring, partition walls (wall to wall), doors on those walls, the entrance, one label per room (floor, purpose), wall_items bound to a wall (windows, shelves, fireplace, beds, stairs up) and floor objects (catalog ids). Code lays it exactly as written — nothing is added, moved, or template-copied for you — and checks it: unknown id, overlap, out of bounds, open walls, unlabelled pockets, wall-face rules, a door that joins nothing, unreachable rooms, landmark placement. A failed check comes back as Rejected / You sent / Fixed call: fix exactly what it names. You get 2 repairs before remaining invalid pieces are left out; also, if omitting an overlapping piece clears all errors on an earlier call, the build succeeds with placement warnings — always check those warnings and restore any omitted piece with review_layout or edit_place.
- layout format: ${LAYOUT_FORMAT}
${LAYOUT_GRID_RULES.map((r) => `- ${r}`).join("\n")}
- Ids: the [Interior catalog] card (generated from the chipset's own room tables) lists pieces suggested for this request first, then every floor, wall, carpet, dais, sized table and object id grouped by category with counts, with its footprint and placement kind (h and w pieces go in wall_items). Use exact ids. find_pieces(category, tags) shows a whole category with placement, art rise and the example rooms each piece is used in — furnish every room with several different pieces that serve it, not the first few of the suggested slice. The older rectangle form (regions + openings: ${LAYOUT_FORMAT_REGIONS.replace(/\s+/gu, " ").slice(0, 120)}…) is still accepted.
- After it is laid you get its picture. Look at it as a player walking in and send review_layout({mapId, problems, patch}) — a patch (remove/add pieces, replace a field) is applied to your layout exactly and validated; an empty patch means nothing to fix. The todo loop asks for these review rounds.
- Design it like a real place: a clear landmark (a big piece the place is built around), distinct functional areas, side rooms or alcoves, furniture and decoration so that no large floor area is empty (typically 20–35+ pieces for a medium shop/room: wall hangings + against-wall fixtures + center islands/shelves/tables + counters + corner props), and walking paths from the entrance to every area.
- ★ "Build one room / one place" means one map — one place — not one cell. Design the room graph inside that map from what the place needs to work: an inn has a hall, a kitchen, stairs and guest rooms; a library has reading rooms and stacks; a shop has the sales floor and a back storeroom; a jail has a guard room, a corridor and cells. Players and the judge expect a place with structure — rooms to walk between, a reason to go deeper, one landmark per room — and a single box reads as unfinished. A single cell is right only for places that really are one room (a closet, a hut, a cell on its own). How many rooms is your call.
- Room kinds you can design in spec.layout: tavern · kitchen · storeroom · cellar · bedroom · inn_room · study · library · living · dining · forge · workshop · alchemy · chapel · treasury · armory · throne_room · great_hall · entrance · corridor · bathroom · cell.
- style: fantasy (default — also wizard towers, alchemy workshops and observatories; telescope and alchemy parts are in this chipset) · wizarding (Hogwarts-style magic «school» buildings) · sengoku (Sengoku/Edo Japan) · murim (Chinese martial arts / wuxia) · campus (modern school / campus) · gothic (gothic manor / mansion) · cyberpunk (neon cyberpunk club/clinic/hacker bunker) · steampunk (Victorian brass workshop/pub/airship) · farm (rural cottage/barn/country tavern) · hunter (modern hunter guild HQ/lab/armory) · occult (occult horror hospital/shrine) · modern / kr-modern (modern city room kit) · jp-modern (Japanese city interiors). You can also pass explicit tilesetId (e.g. tilesetId:"murim_wuxia" or "beodeul_city"). For any theme built with spec.layout, ALWAYS call find_pieces({style}) (or {tileset}) first to inspect that chipset's real floors, walls, categories and object ids. Theme ambient lighting and warm/neon point lights are automatically attached to placed fireplaces, hearths, candles, lanterns, lamps, neon consoles, and windows!
- Changing a laid layout: review_layout, or edit_place({patch:{mapId, layoutPatch:{remove_objects, add_objects, remove_wall_items, add_wall_items, replace}}}), or edit_place({patch:{mapId, set:{layout:{…the full corrected layout}}}}) — relaid exactly; layout places are not limited to 3 rebuilds.`;

/** 칸 배치를 검사하고 까는 표(칩셋 id) — 모델이 명시적 화풍 칩셋(modern_city·cyberpunk_city 등)을 고르면 그 표, 바깥 칩셋이 집 안도 짓고 지금 맵이 그 표를 들면 그 칩셋, 아니면 손 도트 v5. */
function layoutTableFor(project: Project, tilesetId: string, outside: { tileset: string } | undefined, currentMapId?: string): string {
  if (tilesetId !== HAND_INTERIOR_TILESET_ID && (effectiveSpec(project.tilesets[tilesetId]) || HAND_INTERIOR_SPECS[tilesetId])) return tilesetId;
  // 그 게임의 집 안 표(집 안도 짓는 바깥 칩셋의 마을이 선 게임)가 있으면 늘 그 표 — 빌더가 그 표로 깐다(아래 gameTable, 2026-11-17 r8 D2).
  const game = gameInteriorTable(project, currentMapId);
  if (game && effectiveSpec(project.tilesets[game])) return game;
  const shown = interiorTilesetFor(project, currentMapId)?.id;
  return outside && tilesetId === outside.tileset && shown === outside.tileset ? tilesetId : project.tilesets[HAND_INTERIOR_TILESET_ID] ? HAND_INTERIOR_TILESET_ID : tilesetId;
}

/** 이 명세의 칸 배치가 어느 표로 검사될지 — 짓기 전에 make_place 가 «모델이 그 표의 카드를 받았나» 를 본다(빌더와 같은 규칙). */
export function layoutTableOf(project: Project, spec: PlaceSpec, currentMapId?: string): string {
  const at = currentMapId ?? project.startMapId;
  return layoutTableFor(project, interiorTilesetOf(project, spec, at).tilesetId, exteriorLook(project, spec, at), currentMapId);
}

export const interiorBuilder: PlaceBuilder = {
  id: "interior",
  accepts: (spec) =>
    spec.type === "interior"
    || (spec.type === "house" && (hasLayout(spec) || LAYOUT_ONLY_HOUSE_STYLES.has(placeStyleOf(spec) ?? ""))),
  async prepare(spec) {
    const id = interiorTilesetOf({ maps: {}, tilesets: {} } as never, spec).tilesetId;
    if (HAND_INTERIOR_SPECS[id]) await preloadBundledTilesetDefinitions([id]);
  },
  build(run, spec, previous) {
    const notes: string[] = [];
    const missing: string[] = [];
    const prev = previous?.result.state as InteriorState | undefined;
    // 바깥(문이 달린 맵)의 칩셋이 집 안도 지으면 그 칩셋·그 집 양식의 벽면으로 짓는다 — 지금 맵이 그 바깥이다.
    const outside = exteriorLook(run.ctx.project, spec, run.ctx.currentMapId ?? run.ctx.project.startMapId);
    const sheet = prev ? { tilesetId: prev.tilesetId } : interiorTilesetOf(run.ctx.project, spec, run.ctx.currentMapId ?? run.ctx.project.startMapId);
    const tilesetId = sheet.tilesetId;
    if ("note" in sheet && sheet.note) notes.push(sheet.note);
    if (!run.ctx.project.tilesets[tilesetId] && HAND_INTERIOR_SPECS[tilesetId]) {
      const nextProject = { ...run.ctx.project, tilesets: { ...run.ctx.project.tilesets } };
      ensureInteriorTileset(nextProject, tilesetId);
      run.ctx.project = nextProject;
    }
    const roomSpec = roomSpecOf(run.ctx.project.tilesets[tilesetId]);
    if (!roomSpec) return { ok: false, mapIds: [], summary: `실내 칩셋 ${tilesetId} 이 이 프로젝트에 없다`, warnings: [], missingArt: [spec.name], calls: run.calls };

    const mapId: string | undefined = prev?.mapId ?? spec.mapId ?? (askedPlaceTarget(spec) === "new" ? undefined : run.ctx.currentMapId ?? run.ctx.project.startMapId);
    const prevTier = (prev as { tier?: TierState } | undefined)?.tier;
    const houseTier = prevTier ? tierTableOf(tilesetId)?.programs[prevTier.program]?.tier : outside?.tier;
    const tierRooms = houseTier && tierTableOf(tilesetId) && (prevTier || outside?.tileset === tilesetId) ? TIER_MIN_ROOMS[houseTier] : undefined;
    const sentRooms = hasLayout(spec) ? Math.max(1, ((spec.layout as { regions?: unknown[] }).regions ?? []).length, ((spec.layout as { rooms?: unknown[] }).rooms ?? []).length) : 0;
    const smallForHouse = !!tierRooms && hasLayout(spec) && sentRooms < tierRooms;
    const wantRooms = Number.isInteger(Number(spec.hints?.rooms)) ? Number(spec.hints?.rooms) : undefined;
    const gameTable = (outside && effectiveSpec(run.ctx.project.tilesets[outside.tileset])?.looks ? outside.tileset : undefined) ?? gameInteriorTable(run.ctx.project, run.ctx.currentMapId);

    if (hasLayout(spec)) {
      const base = layoutTableFor(run.ctx.project, tilesetId, outside, run.ctx.currentMapId);
      const shown = interiorTilesetFor(run.ctx.project, run.ctx.currentMapId)?.id;
      const tables = [...new Set([base, tilesetId, ...(shown ? [shown] : []), ...(outside ? [outside.tileset] : []), ...(gameTable ? [gameTable] : []), HAND_INTERIOR_TILESET_ID])].filter((id) => !!effectiveSpec(run.ctx.project.tilesets[id]));
      const scored = tables.map((id) => ({ id, ...knownWordCount(spec.layout, effectiveSpec(run.ctx.project.tilesets[id])!) }));
      const explicitStyleTable = tilesetId !== HAND_INTERIOR_TILESET_ID && scored.some((t) => t.id === tilesetId) ? scored.find((t) => t.id === tilesetId) : undefined;
      const best = explicitStyleTable
        ?? (gameTable && scored.some((t) => t.id === gameTable) ? scored.find((t) => t.id === gameTable)!
          : scored.reduce((a, c) => (c.lost < a.lost || (c.lost === a.lost && c.known > a.known) ? c : a), scored[0] ?? { id: base, known: 0, total: 0, lost: 0 }));
      const lt = best.id;
      const ls = effectiveSpec(run.ctx.project.tilesets[lt]);
      if (ls) {
        const others = tables.filter((id) => id !== lt).map((id) => effectiveSpec(run.ctx.project.tilesets[id])!);
        const look = lt === outside?.tileset ? outside : undefined;
        // 자동 견본·티어 방 덧붙이기(buildTierAroundLayout) 배제(2026-12-02):
        // 모델이 작성한 spec.layout 을 그대로 깔고, 바깥 건물 크기 단 정보만 경고로 알린다.
        const laid = buildFromLayout(run, spec, ls, lt, mapId, look, others);
        const outNotes = [
          ...notes,
          ...(lt !== base && laid.ok && lt !== gameTable ? [`laid with chipset ${lt} — ${best.known} of the ${best.total} ids in your layout are that chipset's (this game's houses use ${base}).`] : []),
          ...(lt === gameTable && best.known < best.total && laid.ok ? [`laid with this game's interior chipset ${lt} — ids from another table were swapped for its nearest pieces (each swap is listed in warnings).`] : []),
          ...(smallForHouse && wantRooms === 1 && laid.ok ? [`the building outside is ${houseTier}${outside?.kit ? ` (${outside.kit})` : ""}, but the inside is one room as you asked (hints.rooms 1) — laid exactly as you designed it.`] : []),
          ...(smallForHouse && wantRooms !== 1 && laid.ok ? [`the building outside is ${houseTier}${outside?.kit ? ` (${outside.kit})` : ""} — ${houseTier} buildings have ${tierRooms} or more rooms; the inside is laid as you designed it, ${sentRooms} room(s). Add more rooms directly in spec.layout (review_layout / edit_place) if you want a larger multi-room interior.`] : []),
        ];
        return outNotes.length ? { ...laid, warnings: [...outNotes, ...laid.warnings] } : laid;
      }
    }

    // 자동 견본 복사·티어·비네트·fillBare 배제(2026-12-02): spec.layout 없는 실내는 거절한다.
    return {
      ok: false,
      mapIds: [],
      summary: `Rejected: automatic room-template copying is disabled. Design "${spec.name}" directly with spec.layout — call find_pieces first for exact floor, wall, and object ids on chipset ${tilesetId}, then pass spec.layout to make_place.`,
      warnings: notes,
      missingArt: missing,
      calls: run.calls,
    };
  },
};
