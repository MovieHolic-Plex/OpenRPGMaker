// 조수 v2 가 보는 v1 도구 글의 영어 사본 — v1 레지스트리 글(한국어)은 그대로 두고, v2 노출(toolExposure.ts)만 이 글로 바꾼다.
//
// 왜 (2026-10-30): 「게임 하나 만들어 줘」 한 턴에 v2 모델(gpt-6.1-terra)이 받는 도구 글이 v1 스키마 91.7k 토큰(o200k)이었고 거의 다 한국어였다.
// 싼 모델은 영어로, 짧게 읽어야 한다. d = 도구 설명(짧은 명령형 영어). p = 파라미터 경로 → 영어 한 줄.
// 경로 규칙(toolExposure.ts walkDescriptions 와 같다): properties 는 경로를 늘리지 않고, items 는 «[]», anyOf/oneOf 는 그대로, 나머지 키는 «.키».
// 처음부터 싣는 도구(V2_UP_FRONT)는 p 에 없는 한국어 파라미터 설명을 지운다(형·enum·required 는 그대로). 필요할 때 싣는 도구는 한국어 파라미터 설명을 남긴다(그 도구를 싣는 일은 드물고, 뜻을 잃지 않게).
// 한국어 enum 값·코드가 맞추는 글(예: '버들항 물')은 그대로 두고 영어 풀이를 붙인다.

import { DEFINE_ENDING_DESCRIPTION, RUN_SCENE_TEST_DESCRIPTION } from "@/ai/agentRules";
export interface ToolTextEn {
  /** 도구 설명. */
  readonly d: string;
  /** 파라미터 경로 → 영어 설명. */
  readonly p?: Readonly<Record<string, string>>;
  /** v2 에 내놓지 않는 파라미터 경로(도구는 그대로 받는다) — 그 일에 드물게 쓰는 큰 하위 스키마가 처음 싣는 도구 글자 상한을 먹지 않게. */
  readonly hide?: readonly string[];
  /** true 면 필요할 때 싣는 사본에서도 영어 덮개가 없는 한국어 칸 설명을 걷는다(모델에게 가는 글은 영어 — 자료집 도구 2026-11-16). */
  readonly en?: boolean;
}

const COND = "Page condition. kind=switch → switchId + value(boolean). kind=variable → variableId + op + value(number). kind=item → itemId + present(boolean). kind=selfSwitch → key + value(boolean). kind=partyKnowsSkill → skillId + present. kind=all|any → conditions[]. kind=not → condition.";

export const V2_TOOL_EN: Readonly<Record<string, ToolTextEn>> = {
  // ── up front ──────────────────────────────────────────────────────────────
  // commandHashTarget 은 작은 일 실행기(Pi small-task)의 줄 해시 읽기다 — v2 는 includeCommandHashes 로 충분하고, 이 하위 스키마가 작은 일 도구 글자 상한을 먹어
  // 「돌아다니는 적」 요청에서 place_field_enemy 가 밀려났다(#4833 뒤 aiV2PromptBudget).
  get_event: { d: "Read one event in full (position, graphic, pages, commands). Read it before changing it.", hide: ["commandHashTarget"] },
  find_events: { d: "Search events by name, id, dialogue text, command kind or switch reference. Returns ids, page counts and condition kinds." },
  get_database_records: {
    d: "Read database records ({position,id,name}; include:'full' = all fields). Pick by ids or query (name/id part, or «#3» = list number 3). Page on with offset:nextOffset. collection also takes system (settings) and terms (battle words, currency).",
    p: { ids: "Empty = all.", collection: "actors|classes|skills|items|equipment|enemies|troops|states|commonEvents|elements|… · system · terms" },
  },
  get_story_state: { d: "One-line summary of every story flag (meaning, current value, read/write counts). Cheaper than reading event JSON." },
  find_switch_usage: { d: "Find every event, common event and troop page that reads or writes a switch." },
  list_endings: { d: "List the project's endings with condition clashes and priority-shadow warnings." },
  read_npc_layout: { d: "Read real NPC positions, graphics, movement and blocked paths on a map. Read before placing people." },
  list_npc_graphics: {
    d: "Show character-sheet candidates (picture + name, look, selectionId, nativeGraphic, paired face & bust/full portraitOptions; includes FantasyPeople 200, ScarloxyPeople 126, Wizarding 35, Heroes1 8, Modern 24, Undead 16 & RTP). Copy selectionId. Top 20.",
    p: { query: "Role or look (e.g. 'blacksmith', 'alchemist', 'old woman', '대장장이', '약초사', '성기사'). Empty = mixed NPC candidates." },
  },
  list_resources: {
    d: "Search resources. kind: tile|charset|monster|backdrop|bgm|se (semantic), picture (name/id substring, English words work), faceset (faces, busts, full portraits). kind:'tile' searches the tileset of mapId/tilesetId (default: start map).",
    p: { portraitMode: "faceset only: face | bust | full. Omit = all. query:'*' browses that kind.", mapId: "kind:tile — search this map's tileset.", tilesetId: "kind:tile — search this tileset (wins over mapId).", offset: "Start index (default 0).", limit: "Rows (default 20, max 50)." },
  },
  list_spatial_designs: {
    d: "Find objects and places to stamp. kind:'object' = props and building exteriors (shared rows obj:…, project kits kit:/group:); kind:'place' = rooms, yards, buildings, settlements. Each row has owner (where it belongs), passage, tilesetId, preview. Same-name kits on one tileset fold into one row (variantIds). If several rows share a name and rank, pick by context; if the user just asked for one, stamp that row — the tool varies the look from the project seed and placement. Search the full library before saying something is missing. Page with limit/offset.",
    p: { kind: "object = prop or exterior; place = room, yard, building or settlement; region/world = geography.", query: "Substring of id, name or tags (Korean or English). Search with the name of the thing exactly as the user said it. Only when the user wants a building exterior without naming one, kind:'object' with the exterior tag 건물 외형 lists saved exteriors.", limit: "Shared rows per page (default 40).", offset: "Skip rows (data.shared.nextOffset)." },
  },
  stamp_object: {
    d: "Stamp one object (id from list_spatial_designs kind:'object') with its top-left at (x,y). Pictures from other tilesets are grafted in. Stamping a listed row id (the first of a same-name group) lets the tool pick a variant from the project seed and cell; pass a specific variant id to keep that look. A standing prop is refused if its feet land on wall, roof, water or another object — the refusal names the nearest free top-left; retry there or pass onOverlap:'nearest'. A building (kit with an entrance) is not refused for its spot: it goes on the nearest spot on one height level whose door front can be walked to, trees and props under it are cleared, and the result returns data.entrances ([{x,y,note}]) and data.parts ([{kind:'entrance',x,y,width,front}]) — for a house/enterable building, create its interior (unless exterior-only) and pass that entrance cell to create_transfer_pair. Use fill_region for wide ground.",
    p: { objectId: "Row id from list_spatial_designs (obj:… / kit:… / group:…).", x: "Top-left x.", y: "Top-left y.", layers: "Layers to stamp. Omit = the object's default.", site: "Buildings only; omit it. exact = keep (x,y) and refuse instead of fitting the spot.", onOverlap: "When overlapping furniture or (inside a drag-selected region) an existing house: refuse (default, names a free spot) | nearest (stamp at that free spot; also steps off a cell a person stands on) | replace (clear the overlapped furniture, or demolish and replace an overlapped house inside the selected region).", referencePurpose: "Terrain kits only: the tileset reference purpose id (read that reference first). Optional for finished prop kits." },
  },
  find_empty_ground: {
    d: "Find empty outdoor ground rectangles (largest first) on any chipset — walkable terrain with nothing on it; roads, water and indoor floors do not count. Returns each lot's x,y,w,h, the bare-ground share, and the outdoor props this chipset has. To fill what it finds call furnish_outdoor_area with the same region or area.",
    p: { region: "all | top | bottom | left | right | top-left | top-right | bottom-left | bottom-right | center (default all).", area: "{x,y,w,h} exact search rectangle (e.g. the selected region); overrides region." },
  },
  lay_beodeul_grass: {
    d: "Vary the lawn of a Beodeul (beodeul_city) map so the plain grass cell does not repeat. kind: mix (default — the game's own mix over the whole map or area: bands of tall grass along tree lines, banks, cliff feet and fences, paler grass beside roads, clusters of tufts and flowers) | tall | pale | tufts | flowers | clover | pebbles (one soft-edged drift inside area) | clear. Place drifts along something (under trees, at a bank, by a fence or a house) and leave plain lawn between them; never scatter. Only writes the ground overlay layer on plain grass cells: ground tile numbers, objects, events and walkability stay as they are; cells that already carry a shadow, bank or patch are skipped. Colours follow the game's ground look.",
    p: { kind: "mix | tall | pale | tufts | flowers | clover | pebbles | clear.", area: "{x,y,w,h} in cells. Required for one drift (about 3×2 to 8×5); omit with mix/clear for the whole map.", mix: "Only with kind mix: which mix (omit = the game's own).", seed: "Another arrangement of the same request." },
  },
  furnish_outdoor_area: {
    d: "Fill empty outdoor ground in one call: the tool splits the area into lots, puts a clump (trees / a feature with small props / a patch of low plants and rocks) in each, keeps a walking strip around them, leaves doors, exits and events clear, and undoes any piece that would cut off a reachable event. Works on any chipset that has outdoor prop kits. Give region (or area); props is optional. Returns what it placed where and the bare-ground share before → after.",
    p: {
      region: "Side of the map to fill: all | top | bottom | left | right | top-left | top-right | bottom-left | bottom-right | center (default all).",
      area: "{x,y,w,h} exact rectangle instead of region.",
      props: "Names (or part of a name) of this chipset's outdoor props to use, e.g. 나무 (tree), palm, cactus, lamp — find_empty_ground lists them. Omit = the chipset's trees, bushes and rocks.",
      amount: "few = a handful (about three small groups) — use it when the request says «a few», «몇 그루», «조금»; fill (default) = fill the empty ground.",
      style: "auto (default) | grove | garden | plaza | pond — the last four only on monster-collecting sheets.",
      seed: "Change for a different arrangement.",
    },
  },
  move_event: {
    d: "Move an event to another cell of the same map and get back the cell it landed on. Give ONE target: x,y (a cell) · dx,dy (cells from where it stands — dx -2 = two cells left, dy 1 = one cell down) · where (a place word; the tool picks a free walkable cell that blocks no path, so you need no coordinates). An unfit cell moves to the nearest fit one within 3 cells. To relocate, move — do not delete and recreate.",
    p: {
      x: "Target cell x (with y).", y: "Target cell y (with x).",
      dx: "Cells to the right of its current cell (negative = left).", dy: "Cells below its current cell (negative = up).",
      where: "Place word instead of coordinates: 입구 (entrance) · 광장 (square) · 문 앞 (in front of the door) · «X 옆/앞/뒤» (beside / in front of / behind X — X is an object label like 카운터·우물·침대 or the name of another event) · 구석 (corner) · 창가 (by the window) · 북쪽 벽 (north wall; also 남·동·서) — add a room word (홀·부엌·침실) to stay inside that room.",
      from: "Entry cell used for the reachability check (copy the lint candidate's from). Omit = start position / local reachability.",
    },
  },
  remove_event: { d: "Delete an event from a map (destructive)." },
  patch_event_page: {
    d: "Change only the given fields of one page of an existing event (graphic, commands, conditions, trigger, movement, animationType, priority, name). Other fields and pages stay. Sending commands replaces that page's whole command list — include the commands to keep. To add, delete or reorder pages use upsert_event replacePages:true or add_event_page.",
    p: { pageIndex: "0-based. Ignored if pageId is given. Default 0.", set: "Page fields to change only, e.g. {graphic:{sprite:{type:'bundled',id:'…'},pattern:73,direction:'down'}} or {commands:[…]}." },
  },
  add_event_page: {
    d: "Append one page to an existing event; other pages stay. The new page inherits graphic, trigger, priority and movement from copyFrom (default page 0) and overrides what page gives. At runtime the LAST page whose conditions hold runs, so put the after-progress page later (position default: end).",
    p: { page: "New page fields, e.g. {name:'after', conditions:[{kind:'switch',switchId:'sw_q_done',value:true}], commands:[{kind:'text',body:'…'}]}. id defaults to <eventId>_p<n>.", copyFrom: "Page index (0-based) to inherit graphic/trigger/priority/movement from. Default 0.", position: "Insert index (0-based). Omit = last." },
  },
  upsert_event: {
    d: "Create an event, or partly update one (only the top-level fields you send change; omitted pages, graphic, coordinates stay). Prefer higher tools (add_people/add_event/place_chest/create_transfer_pair). pages replaces the whole page array — on an existing event send replacePages:true with it; to change one page use patch_event_page. Lines, choices and effects live only in commands, e.g. {kind:'choices',options:[{text:'Yes',branch:[…]}]}. Show/give an item = {kind:'presentItem',prompt,options:[{itemId,branch}],otherwiseBranch,cancelBranch,consume}. Boss result = {kind:'battleProcessing',troopId,branchOnResult:true,victoryBranch,defeatBranch,escapeBranch}.",
    p: {
      replacePages: "true = replace the whole pages array (add, delete, reorder).",
      "commands[]": "Event command. kind picks the command; e.g. {kind:'text',speaker,body}, {kind:'setSwitch',switchId,value}, {kind:'changeItem',itemId,amount}, {kind:'transfer',mapId,x,y}, {kind:'triggerEnding',endingId}.",
      "pages[]": "EventPage. Lines, choices and effects go in commands only (no page.lines/text/face).",
      "pages[].conditions": "All must hold. The last page whose conditions hold runs — put the default page first, conditional pages after.",
      "pages[].conditions[]": COND,
      "pages[].conditions[].value": "switch/selfSwitch: boolean. variable: number.",
      "pages[].conditions[].present": "item/actor condition: true = has / joined, false = lacks.",
      "pages[].conditions[].key": "selfSwitch key (A|B|C|D).",
      "pages[].graphic.pattern": "Frame number in the sheet (not the character slot). Copy nativeGraphic from list_npc_graphics.",
      "pages[].graphic.blendMode": "add = glow/fire/ghost, screen = soft light, multiply = shadow. Omit = normal.",
      "pages[].animationType": "fixedGraphic for still objects, normal for walking characters. Never 'none'.",
      "pages[].movement": "EventPageMovement. custom adds route, chase adds pursuit.",
      "pages[].movement.type": "fly = birds/butterflies drifting freely over the map.",
      "pages[].movement.sightAlert": "chase only: {emote,holdMs} balloon and pause when first seen.",
      "pages[].movement.approachStyle": "chase only: dash | pounce | hop | swoop | lumber | float | slither.",
      "pages[].movement.chaseBrain": "chase only, how it hunts: auto (omit; by approach style) | smart (hears footsteps, cuts you off, surrounds in groups) | beast (notices from far, charges straight) | knight (wide watch, blocks the way out) | ghost (through walls, sees past them) | classic (old: sight only).",
    },
  },
  run_scene_test: {
    d: RUN_SCENE_TEST_DESCRIPTION,
    p: { steps: "SceneStep[]", "steps[].kind": "Step kind.", "steps[].skillId": "useFieldSkill: field skill id.", "steps[].target": "useFieldSkill: event id in front (check).", "steps[].actorId": "useFieldSkill: who uses it (omit = first who knows it)." },
  },
  create_transfer_pair: {
    d: "A door, back door, exit, stairs or teleport between two maps — this one call is all it takes (no room rebuild, no door tile needed): {a:{mapId,x,y}, b:{mapId,x,y}} creates the two-way pair. For a stamped/placed house or building, pass its returned entrance door cell ({x,y}) or doorFront with doorAt ({x:front.x,y:front.y,doorAt:{x:door.x,y:door.y}}) — never a roof corner or bare floor beside the door. With a door picture (doorAt, or x,y on a door/stairs cell) the trigger sits on the door cell (widened across multi-tile doors). Landing cells and facing are chosen automatically. Unreachable or sealed ends fail. 'Link this map north of X' = an exit on X's north edge (small y).",
    p: { a: "{mapId,x,y} end A (optional doorAt:{x,y})", b: "{mapId,x,y} end B (optional doorAt:{x,y})", trigger: "door (default): trigger on the door cell. front: old behaviour (cell in front) — special cases only." },
  },
  place_chest: {
    d: "Place something the player takes once: a treasure chest (default), or an item lying on the ground (look:\"item\"). Examining it gives contents (item/gold) once; self switch A remembers it. look:\"item\" shows the item's own icon on the cell and the icon disappears when it is picked up — do not draw an object or use a transparent event for a pickup. Always use this for chests and pickups (not upsert_event/add_event). Decorative boxes are objects, not chests. Water cells are refused.",
    p: { contents: "{itemId?: string, count?: number, gold?: number} — itemId or gold, at least one. count = how many of the item (default 1). The item must exist (upsert_item first).", look: "chest (default) | item = the item lies on the ground and is picked up." },
  },
  declare_story_flag: {
    d: "Give a switch or variable a story meaning. action: declare | update | rename | retire. declare without targetId picks a free slot. To fix only the description use update with id + description.",
    p: { id: "kebab-case story flag id.", newId: "action=rename: new id.", targetId: "Switch/variable id or number (e.g. sw_0003, S3, 3)." },
  },
  set_start_position: { d: "Set the game's start map and cell. Fails on an unwalkable cell." },
  set_field_hud: {
    d: "Pick or turn off what is always drawn over the field. Pick by what the theme DRAWS, not by its name; the result's onScreen lists what the player will see, and gauges and party rows that cannot change on the field are left out (unused) — in a turn-based game HP lives in the battle screen and the menu. off:true = nothing but the objective line (most story, mystery, romance games). If you do not call this, the finish step picks one from what the game uses.",
    p: { theme: "What is drawn on the field: classic = nothing (stats live in the menu) — turn-based JRPG; hearts = HP hearts + gold; horror = petal life; chase = nothing; party = party HP rows (only where HP drops on the field); collector = area name; minimal = small hearts + clock; farm = clock, gold, energy, tools; survival = tools, food, HP, stamina; adventure = HP and MP bars + 5 tool slots + stamina ring — real-time action combat only.", off: "true = hide the whole HUD (objective line stays).", vitals: "Body gauges: HP, MP, stamina, energy — false hides all of them.", clock: "Calendar/clock.", tools: "Tool slots.", objective: "Objective line (kept on unless set to false).", font: "HUD font: auto | pixel | round | clean.", panel: "HUD shell panel: dark | paper." },
  },
  simulate_battle: {
    d: "Simulate a battle N times headlessly; returns win rate, average turns, potions used and remaining HP (seed = repeatable).",
    p: { partyActorIds: "Party actor ids for the test. Omit = start party (test bosses with the party after allies join).", inventory: "{ itemId: count }.", potionItemId: "Healing item used at low HP.", switchesOn: "Switch ids on at start (battle pages gated by earlier choices). Omit = all off.", n: "Runs (default 50).", seed: "PRNG seed.", battleFlow: "gauge (default) | strict turn-based.", activeSlots: "Override of simultaneous party slots.", useSkills: "true = allies use the auto-battle AI (skills, heals, combos). Default false = attack + potions only.", strictScript: "strict only: per-round commands, e.g. [[{actorId:'actor_hero',command:'attack',target:'enemy-1'}]]." },
  },
  upsert_actor: {
    d: "Create or update an ally actor (existing id: only the sent fields merge). Renaming = send only id and name.",
    p: { appearanceId: "Shared character appearance record id.", characterIndex: "Slot in the character sheet (0–7). Default 0.", battleCharacterResourceId: "Side-view battle sheet id. \"\" clears it (the actor then stands in battle with its walking chip — do this after swapping the hero's walking chip).", battleScalePercent: "Side-view battle size %, 50–300 (default 100).", parameterCurves: "Level 1–99 stat curves. [Lv1] or [Lv1, Lv99] fills the curve. The actor's curve is the real battle stat.", initialEquipment: "{ slotId: equipmentId }.", "options.autoTactic": "attackAll | healFirst | conserveMp | followOrders. Omit = balanced.", "learnedSkills[].tp": "Tech-point threshold (≥1); learned when both TP and level are met.", skillIds: "Legacy alias for learnedSkills.", stateRates: "{ stateId: A|B|C|D|E }", elementRates: "{ elementId: A|B|C|D|E }", battleCommandIds: "This actor's own battle command menu (up to 7 ids). [] = class commands." },
  },
  upsert_troop: {
    // troop.afterBattle(전투 뒤 명령)은 v2 사본에서 숨긴다 — 작은 일의 처음 싣는 도구 상한(34,000자)에서 place_field_enemy 를 밀어냈다. 도구는 그대로 받는다.
    hide: ["troop.afterBattle"],
    d: "Create or update an enemy group (troop). Existing id: only the sent fields merge.",
    p: { troop: "Partial troop record. To edit, send id + the fields to change.", "troop.members[].partOf": "Multi-part enemy: index of the main body member.", "troop.members[].partTag": "Part tag; when this part falls, body actions with the same requiresPart are blocked.", "troop.previewBackgroundResourceId": "Battle backdrop: battle-scenery-plains | -forest | -cave | -snow | -desert (side view), or an uploaded picture id.", "troop.backdropLayers[]": "One backdrop layer.", "troop.backdropLayers[].preset": "fog | clouds | mist | rain | snow | embers | stars | lightRays | glow | night | smoke.", "troop.backdropLayers[].front": "true = in front of battlers.", "troop.teamSwapCost": "Team swap cost for this troop: free | gauge | turn.", "troop.victoryBanner": "Big victory banner text for this troop (max 40 chars). Empty string clears it (falls back to terms.battleVictory, then the default)." },
  },
  set_encounter_table: {
    d: "Replace a map's random-encounter table (weighted, conditional). Turn it on only when the request asks for random encounters; visible enemies are place_field_enemy.",
    p: { "entries[].levelMin": "Wild level minimum (species troops only).", "entries[].levelMax": "Wild level maximum.", "entries[].conditions.locationId": "Only inside this map location (id or name).", "entries[].conditions.terrainId": "Only on this terrain tag (e.g. 'terrain_grass').", encounterRate: "Omit = default when 0. 0 explicitly = off." },
  },
  place_field_enemy: {
    d: "Place one visible field enemy (symbol encounter); touch starts battle, beaten stays gone by default. behavior: stationary | patrol (closed loop) | chase (notices in sightRange, '!' balloon, chases, gives up when far). Call once per enemy (3–6 per map, varied troopId/behavior); sprite matches lead enemy art (3×3 giant undead bosses auto-fit). Refused in towns/interiors, within 2 cells of start/exits, or unreachable cells (3 s / 3-cell entry grace protects door guards). Not for story bosses (add_boss_encounter) or random encounters (set_encounter_table).",
    p: {
      troopId: "Troop id (upsert_troop first). Omit + graphic = pick troop matching graphic.",
      behavior: "Default stationary.",
      patrol: "patrol or chase: {length?:1..8, axis?:horizontal|vertical} or {directions:[up|down|left|right…]} (closed loop).",
      sightRange: "chase: sight cells, 2..12 (default 4).",
      coneDegrees: "Sight cone 30..180° (default 90).",
      chaseStepMs: "ms/cell while chasing, 90..3000 (hero 160).",
      alertMs: "'!' pause before chase, 0..3000 ms (default 300).",
      searchMs: "Search duration after losing sight, 0..20000 ms (default 3500).",
      rush: "true = sprint after noticing (guards, hunters).",
      rushStepMs: "Sprint ms/cell, 30..150 (default 110; 30–60 = instant pounce).",
      brain: "Chase brain: auto (default) | smart (hears footsteps 3 walk / 8 run, cuts off, surrounds) | beast (+3 sight, front half-circle, charges) | knight (160° watch, blocks path / surrounds) | ghost (sees & passes walls) | classic (sight only, pauses on '!'). All battle on touch and investigate lever/switch sounds.",
      rushSteps: "Sprint length in cells, 1..30 (default 10).",
      vision: "chase: any (default, all around) | cone (only in front).",
      giveUpRange: "chase: give up and return beyond this many cells.",
      pace: "Chase speed: slow | normal (default) | fast.",
      approachStyle: "chase: dash | pounce | hop | swoop | lumber | float | slither | walk | auto (default, by enemy kind).",
      graphic: "Omit = existing pixel art found by the lead enemy's name.",
      "graphic.selectionId": "Copy charset:<sheet>:<slot> from list_npc_graphics/list_resources.",
      "graphic.query": "Look to search for.",
      alert: "Balloon: exclamation (default) | none.",
      canEscape: "Can flee (default true).",
      respawnSec: "0 (default) = gone once beaten; N = respawns after N s.",
      clearSwitchId: "Switch turned on when beaten (auto if omitted).",
      appearSwitchId: "Only appears when this switch is on (alarm scenes).",
      vanishSwitchId: "Disappears when this switch is on.",
      checkpointOnEntry: "Retry from this map's entry after a game over here.",
      factionId: "Faction id (set_factions).",
    },
  },
  define_ending: {
    d: DEFINE_ENDING_DESCRIPTION,
    p: {
      conditions: "Ending conditions (same shape as page conditions).",
      priority: "Higher wins. Default 0.",
      presentation: "Final screen after the epilogue: title, credits (newlines kept), tone warm|dark, backgroundResourceId.",
      "presentation.kicker": "Small line above the title.",
      "presentation.badge": "Badge over the ending art (empty = HAPPY ENDING / To be continued in the game language).",
      "presentation.finalTitle": "Big final text (empty = 'The End'; act ends '제1막 끝').",
      "presentation.portraits": "Full portraits on the ending art. Empty = automatic for affection endings; none if the art already shows them.",
      epilogue: "Cutscene beats shown before the final screen.",
      continueTo: "Act-end that continues to the next act: the final button moves to this map/cell instead of the title. null clears it.",
    },
  },
  set_project_settings: {
    d: "Project settings: title, author, terms, resources, start party, battle.*, touchControls, fonts, dialogue.*, fieldHud, newGamePlus, chapter (playResolution/cameraZoom/smallMapFill ONLY if user asked). Only given fields change.",
    p: {
      fonts: "Shared fonts by role (ui, pixel, mono). \"\" resets a role.",
      touchControls: "Phone/tablet controls (desktop unaffected). Defaults are fine; tapToMove:false for puzzle maps.",
      displayFilter: "Retro screen filter: scanlines | crt. Retro games only.",
      smallMapFill: "Auto-zoom tiny rooms. Change ONLY if user asked.",
      cameraZoom: "Global zoom 0.25–6 (default 1). ONLY if user asked; integer 1–2 on ≤540p.",
      fieldGuides: "off = no automatic field guidance: no goal glow, no goal arrow, no ▼ over people and examine spots, and the objective line shows only its sentence without the «(… entrance: west → name)» tail. Games you build ship with it off, so the scenes and lines must show the way themselves. Author-set page.glow and nearSparkle stay. on = turn the guidance on — only when the user asked for a guide arrow or target marker.",
      playResolution: "Logical resolution (pixel density). ONLY if user asked; >540p needs matching cameraZoom.",
      "battle.teams": "FF6-style team swap battles (2–4 teams). [] = off.",
      "battle.uiStyle": "retro2003 = pixel side view (default) | pokemon = monster face-off.",
      "battle.hitFeel": "impact (default) | light | calm (no shake/flash).",
      "battle.look": "Side-view battle skin. preset resets to that preset; other fields override.",
      "battle.look.preset": "pixel (default, retro) | line | teal | pattern | ink (dark/eastern) | …",
      "battle.atbMode": "gauge only: active = enemies act while the menu is open. Default wait.",
      "battle.backdrop": "field = battle over the surrounding field. default = troop/terrain backdrop.",
      "battle.presentation": "onField = Chrono-style battle on the field without a transition.",
      "battle.formationRoll": "true = roll pre-emptive/surprise/back attacks; symbol encounters use contact direction.",
      "battle.allowAutoBattle": "false = no player auto-battle.",
      "battle.clearStatesAfterBattle": "true = clear party ailments after battle.",
      "battle.revealWeakness": "never | afterDiscovery (default) | always.",
      "battle.staging.effectivenessFeedback": "show (default) | hide = no 'Weak!' tag, no 'super effective' sentence ending, no 'hit a weakness' summary after hits; only the damage number (for games where the weakness is discovered by damage size). Charge telegraphs stay.",
      "battle.staging.pace": "quick (default) | steady = slower action motion and longer pauses between actions (use when the battle feels too fast).",
      saveAccess: "savePoints = save only at save points (place_savepoint). anywhere (default).",
      dialogue: "Default NPC dialogue window look, font and text sound for the whole game.",
      "dialogue.style": "Pick one for the game's tone: glass (default, neutral) · dual-fullbody-veil (romance, two full portraits) · pixel-cinematic (16-bit relationship scenes) · classic (windowskin PC RPG) · retro-black (8/16-bit fantasy JRPG) · retro-blue (epic kingdom JRPG) · handheld (monster collecting) · double-line (modern quirky adventure) · mono-heavy (comic/creepy, school ghost story) · white-card (emotional platformer) · wood (farm/life sim) · joseon (Korean historical) · cream (cute animal village) · gold (myth/tragedy cutscenes) · skew (urban action) · float (quiet gothic horror) · terminal (SF/cyberpunk).",
      "dialogue.font": "Dialogue font. Usually omit — the style picks one.",
      "dialogue.speed": "Text speed multiplier (1 = default; calm 0.8, brisk 1.2).",
      "dialogue.punctuationPause": "Pause at commas/periods (default true).",
      "dialogue.keepActorsVisible": "Lower the camera so the two speakers stay visible above the window (romance/daily/mystery).",
      fieldHud: "Exploration HUD widgets. Replace genre widgets that do not fit (e.g. a gauge of collected lanterns) or widgets:[] to hide.",
      "fieldHud.menuStyle": "ESC menu look. project = follow the project menu setting.",
      "fieldHud.objective": "Top-right 'current objective' line (objective chips write it).",
      newGamePlus: "New Game+: after an ending, a title entry restarts carrying what carry lists.",
      "newGamePlus.carry": "levels | skills | equipment | inventory | gold | techPoints | party.",
      chapter: "Chapter label from a variable's value, shown in the ESC menu and save slots.",
      "chapter.variableId": "Existing variable id.",
      "chapter.labels": "Value (integer string) → label, e.g. {\"1\":\"Chapter 1\"}.",
    },
  },
  recommend_opening_engine: {
    d: "Recommend the best OPRN opening engine from the 5 Core Engines (hd2d-diorama, 2d-animatic+depth-mesh-25d, ps1-retro-3d, pixelated-3d, voxel-baked-ao) for a game's genre, setting, mood, and style preference, returning bundled HD-2D sprite IDs and next authoring tool.",
    p: { genre: "Game genre.", setting: "World/setting.", mood: "Atmosphere (dawn|dusk|noir|cozy|epic|horror).", stylePreference: "Explicit engine/style preference." },
  },
  compose_3d_opening: {
    d: "Compose a declarative WebGL 3D/2.5D multi-shot opening in ONE call using hd2d-diorama, depth-mesh-25d, ps1-retro-3d, pixelated-3d, or voxel-baked-ao. Preserves author_opening_stage.",
    p: { spec: "Declarative Opening3DEngineSpec with engine, title, subtitle, placements/modules, and 1..8 camera shots.", musicResourceId: "Looping BGM resourceId.", target: "opening (default) | title-intro." },
  },
  compose_opening: {
    d: "Compose a full-bleed 480×270 cinematic opening in ONE call (full-color Ken Burns key-cg without 64-color posterization, live map-tour, beat-synced title-card, optional landscape parallax, captions, transitions, bundled SFX with BGM ducking). Preserves author_opening_stage.",
    p: { shots: "Ordered 2–6 shots with template (key-cg|map-tour|title-card|day-sky|sunset-sky|night-sky|cloud-sea|mountains|sea), mood (dark|noir|warm|dusk|bright for title-card), motion, fx[], sfx, transition, captions[], resourceId, mapId, focus, title, subtitle.", bpm: "Tempo for beat alignment (default 80).", musicResourceId: "Looping BGM for the opening.", letterbox: "Bar ratio 0..0.2 (default 0.12)." },
  },
  set_opening: {
    d: "Save the opening (system.opening) scene list and BGM. Turn it off with {enabled:false} (scenes kept). Omitting scenes keeps the current ones. Single edits: edit_opening.",
    p: { enabled: "false = no opening (the game starts on the start map). Omit while giving new scenes = on.", musicResourceId: "Looping music. Empty = remove.", scenes: "The whole scene list (replaces it). Omit = keep.", "scenes[].narrationAudioResourceId": "Empty = no voice." },
  },
  edit_opening: { d: "Add/insert (index), update/delete/move (sceneId) one opening scene, or change settings.", p: { scene: "One scene (same shape as set_opening scenes[]).", "scene.narrationAudioResourceId": "Narration voice resource id. Empty = no voice." } },
  list_opening_media: { d: "List opening media ids with mood, use cases, series and cautions. query words are ANDed. Preview a picture with show_opening_image." },
  author_opening_stage: { d: "Author the opening as an in-engine scene on a real map: New Game starts at mapId x,y (after any picture scenes), the beats cutscene plays once (NPC events walk move routes, camera pans, weather, narration), then transfers to the project start. Default for any opening where characters move; pictures only for close-up CG. It replaces the automatic map-still opening (scenes bp-open-*); picture scenes you authored stay in front.", p: { mapId: "Stage map (a real game map).", x: "Cell where the stage opens (camera start). Omit x and y to let the tool pick: the start position on the start map, else the free walkable cell nearest the map centre.", y: "With x.", beats: "Same beats as script_cutscene." } },
  create_opening_animatic_shot: { d: "Add an empty composited opening shot. Replacing needs replace:true together with clearLayers:true. track:'title-intro' = intro before the title screen.", p: { track: "opening = after New Game (default) · title-intro = before the title screen." } },
  place_opening_background: { d: "Lay a full-stage background layer correctly (x,y are anchor points — do not hand-fill). Give mapId instead of a picture to use the game map itself as the background: focus {x,y} = map cell at the centre, zoom 1 = 1:1. People are not drawn — add them with place_opening_charset_actor.", p: { sampling: "nearest (default) = pixel art / maps. linear = painted key art scaled down." } },
  place_opening_charset_actor: { d: "Place a bundled 24×32 character chip as an opening actor with a stepping walk, tagged with its scene role." },
  inspect_opening_timeline: { d: "Review the opening per shot: layers, motion, poses, cues and empty-stage problems.", p: { track: "opening (default) | title-intro." } },
  set_opening_caption: { d: "Bottom letterbox caption track: per-cue text, colour and typing speed; fades out on the last cue." },
  make_opening_storybook: { d: "Assemble a 4–8 panel storybook opening (world → rupture → stakes → invitation → handoff). Default progression:'confirm' advances lines on Enter while keeping the illustration mounted." },
  author_forest_route: {
    d: "Build 1–5 winding forest (or open field) maps chained from one edge (north|south|east|west) of fromMapId, linked automatically. moods[i] = normal|dim|dark|night|fog|darkfog (real lighting/fog; a night forest is 'night', not 'dark'). hiddenPerMap hides examine-once items in tree gaps. terrain: forest (default) | field (open meadow) | edge (meadow then a tree wall). The last map ends in a dead-end clearing (boss/shrine spot). You design each map's route in designs[i] (bends, branches, clearings) to fit the story, different from routes built before. This tool places no monsters or encounters. Result data.maps[i] = {mapId, entry, exit, clearing (boss/shrine), terrain, treeline?, deadEnds[{at, end}] (branch ends — chest spots), enemySpots[] (field enemy spots for place_field_enemy), encounters:'none', design}.",
    p: { fromMapId: "Map to link the forest to (usually the village).", count: "Number of maps, 1–5.", names: "Map names (omit = '숲 1'…).", hiddenPerMap: "Hidden items per map, 0–3 (default 0).", hiddenItemIds: "Item ids for hidden items (cycled; none = gold).", terrain: "forest (default) | field | edge.", terrains: "Per-map terrain (index i).", linkFrom: "false = do not cut a path or transfer on the start map edge (enter by your own event at data.maps[0].entry). Default true.", designs: "Per-map route design (you decide). Omitted = default frame (bends 4, no branches).", "designs[].bends": "Number of bends, 1–6.", "designs[].sway": "How far the path swings: gentle | normal | wide.", "designs[].entryAt": "Where the path enters across the map, 0–1 (0 = left).", "designs[].exitAt": "Where it leaves, 0–1 (ignored on the last map, which ends in a dead-end clearing).", "designs[].width": "Path width: narrow | normal | wide.", "designs[].branches": "Side branches off the main path to dead ends (max 4).", "designs[].branches[].at": "Where the branch splits off along the path, 0–1 (0 = entrance side).", "designs[].branches[].toward": "left | right.", "designs[].branches[].length": "Branch length, 0–1.", "designs[].branches[].end": "What the dead end holds: chest | clearing | nothing.", "designs[].clearings": "Clearings beside the main path (max 4).", "designs[].clearings[].at": "Position along the path, 0–1.", "designs[].clearings[].size": "small | medium | large.", "designs[].clearings[].toward": "left | right | center." },
  },

  // ── on demand (one or two lines; the Korean parameter notes stay) ─────────
  create_quest: { d: "Create a playable quest from a declarative QuestDef: events, progress flags and objective metadata. 27 presets + custom; objectives talk|collect|kill|reach|inspect|deliver|choice|escort|craft. An existing NPC used as giver or target keeps what it does (own lines, shop/inn, speaker name, face, movement): quest pages are added after its own pages and run only while the quest or step is open; afterwards the NPC is back to its own lines (dialogue.afterComplete gives it a new line). One NPC can give several quests. Write the giver's own words in dialogue: offer (how they ask) and accepted (their reply) — summary is a description and is never spoken by the giver." },
  // 장비 칸(equipmentProfile, 1.3천 자)은 내놓지 않는다 — 무기·방어구는 upsert_equipment 가 쓴다. 「새 아이템 … 가격은 30G」에서 이 도구가 글자 상한에 40자 차이로 밀렸다(2026-11-11).
  upsert_item: { d: "Create or update an item record (existing id: only the sent fields merge). Healing amounts, prices and effect skills go here. Weapons and armour: upsert_equipment.", hide: ["item.equipmentProfile"] },
  upsert_equipment: { d: "Create or update a weapon/armour record (existing id: only the sent fields merge). damageDealtPercent, damageTakenPercent, criticalRate." },
  set_shop_stock: { d: "Edit an NPC's shop stock: add:[{itemId}] adds to what it sells, remove:[itemId] stops selling those, stock:[…] replaces everything. Only pages that already hold a shop change (quest pages are left alone); an NPC with no shop becomes one — the canonical way to make 'talk to this NPC to open a shop'. Selling is on." },
  set_sell_prices: { d: "Upsert the sell-price table (system.sellPrices) by itemId; removeItemIds deletes rows." },
  upsert_craft_recipe: { d: "Create or update a crafting recipe (system.craftRecipes); ingredient/output item ids are checked." },
  upsert_class: { d: "Create or update a class record (existing id: only the sent fields merge). Equipment permissions live here." },
  upsert_skill: { d: "Create or update a skill record. In retro2003 battles give new skills a retroChoreographyId (list_retro_choreographies) or they look like a plain slash." },
  set_party: { d: "Change the party only. scope=start (default) sets the new-game party and the session party; scope=session only the current one." },
  add_companion: { d: "Author a follower who walks behind the player: append to an existing event (target.eventId — goes on the page that runs when the player talks at game start) or create one (target.mapId/x/y; trigger:'talk' joins on talk). joinParty:true also puts the actor in the battle party; an existing NPC then leaves the map after joining and, with who left out, the actor is made from that NPC — «talk to X and X joins the party» is this one call.", p: { action: "add (default) | remove.", who: "{actorId} | {query:'cat'} | {textureKey, characterIndex}. With joinParty and target.eventId it may be left out.", target: "{eventId} = add to that existing event · {mapId,x,y} = create a new event there.", trigger: "New event only: talk (default) | autorun (joins once on map entry).", name: "Companion display name (default: actor name or query).", hidden: "true = invisible follower (graphic who only).", all: "action:'remove' — remove every follower." } },
  upsert_enemy: { d: "Create or update an enemy record. Bosses get role:'boss' (stats are raised to a safe floor against the start party and a simulated result is returned). elementRates keys are database.elements ids.", p: { role: "boss = stats you did not give are filled with the threat floor against the start party (values you gave stay). Omit = judged from boss/보스 in the id or name." } },
  upsert_troop_battle_page: { d: "Create or update one troop battle-event page (boss phases, battle scripts). Validates conditions and commands; check simulate_battle phaseCoverage after." },
  place_npc: { d: "Place an NPC event with lines (v1). Prefer add_people. Chests, storage and save points have their own tools." },
  upsert_common_event: { d: "Create or update a common event (custom logic only — prefer higher tools)." },
  set_npc_schedule: { d: "Give an existing NPC a timetable (needs configure_time_system{enabled:true} first): schedule:[{when:{timePhase:'night'} or {hourRange:[18,24]}, at:{x,y,mapId?}}] — while `when` matches the game time the NPC stands at `at`; otherwise where it was placed." },
  configure_time_system: { d: "Set up game time / calendar. enabled:false removes system.timeSystem. On a clock that is already on, only the fields you send change (the onDayEnd hook that set_deadline_ending made stays unless you send onDayEnd)." },
  place_savepoint: { d: "Place a save point (glowing crystal). Examining it records a retry checkpoint and opens the save menu (mode both); heal:true also heals. mode:'heal' = a healing spot instead: examining it fully heals the party and never saves («healing spring») — one call." },
  set_session_start: {
    d: "Set the new-game start state: gold, inventory and party. Only the fields you send change. «Start the game with 3 potions» is this one call — do not hand start items out with an auto event.",
    p: { gold: "Start gold. 0 counts only when gold is the only field sent.", inventory: "{ itemId: count } — replaces the whole start inventory, so include what must stay. {} counts only when it is the only field sent.", partyActorIds: "Start party actor ids. An empty list is ignored." },
  },
  duplicate_event: {
    d: "Copy an event with all its pages and commands to another cell or map — the canonical way to put «one more of the same» chest, NPC or sign. It lands on a valid cell at or near x,y.",
    p: { fromMapId: "Map of the original.", eventId: "Event to copy.", toMapId: "Target map (may be the same map).", newId: "Id for the copy (omit = generated)." },
  },
  script_cutscene: { d: "Write one scene as a beat timeline and add it as an event page; player control is locked while it plays and unlocked after. Plays once when entering a zone (preferred for approach cutscenes): trigger:'locationEnter' with locationId or area:{x,y,w,h,name?} (once defaults to true). Plays once when the map is entered: trigger:'auto', once:true. Plays once a condition holds: trigger:'auto', requiresSwitches:[…], once:true. A one-line narration on entering a map is {mapId, trigger:'auto', once:true, beats:[{kind:'narrate', text}]}. Beat kinds: say · narrate · text · approach · faceToward · faceEachOther · clash · exitVia · enterVia · moveActor · look · emote · camera · wait · fade · flash · shake · tint · letterbox · picture · music · weather · particles · switch · transfer · ending (shapes are in the beats schema)." },
  place_battle_blocker: {
    d: "Place a visible enemy that blocks the way: examining it shows the intro lines, starts the troop battle, and after a win it is gone for good. Without graphic the walking chip is found by the lead enemy's name; if none matches, a generic hooded-monster chip is used and named in the result.",
    p: { clearSwitchId: "Switch set on victory (omit = generated).", intro: "Lines before the battle.", victory: "Lines after winning.", victoryItems: "[{itemId, amount}] given on victory.", fightMovement: "fixed (default, stands guard) | random (wanders).", graphic: "{textureKey, characterIndex} or {query}. Omit to let the tool pick." },
  },
  set_scene_mood: { d: "Apply a map mood preset (weather + lighting) in one call. applyMode 'map' sets the map default lighting and entry weather." },
  remove_map: { d: "Delete a map (destructive). Transfers into it are cleaned up; the user confirms before it applies. Not the start map." },
  author_snow_route: { d: "Build 1–3 snowfield route maps (snowy pass, frost road, ice field) chained from one edge of the start map, Beodeul snow art only; ice gaps optional." },
  place_search_containers: { d: "Place several searchable barrels/chests/jars/drawers at once: search animation, loot once, 'empty' afterwards, optional owner who scolds if they see you." },
  place_examine_hotspots: {
    d: "Make things examinable: the player faces the spot, presses the action key and reads lines (a sign, a fireplace, a gravestone, a bookshelf). One call places several: hotspots:[{on|at, name, lines, once?, itemId?, setSwitch?, readable?, graphic?}]. The spot sits ON the object's cell, so the object itself is what the player sees — no picture is needed there. For an object already on the map give on:'<its name>' (fireplace, signpost, well…) and the tool finds its cell; for an object you just stamped give at:{x,y} of that cell. A spot on bare ground with no graphic is invisible (the result warns). This is the tool for «examine X → text»; add_event is for staged scenes.",
    p: { hotspots: "[{on?: object name already on this map, at?: {x,y} cell of the object, name, lines: string[], once?: true = only the first time, itemId?: give this item, setSwitch?, readable?: true = parchment page window, graphic?}] — give on or at." },
    // 조사 뒤에 도는 컷신 비트(8천 자 스키마)는 내놓지 않는다 — 실으면 표지판 요청에서 stamp_object · list_spatial_designs 가 글자 상한 밖으로 밀린다. 연출은 add_event.
    hide: ["hotspots[].beats"],
  },
  replace_text_in_project: { d: "Replace text across the whole project at once (dialogue, choices, speaker names, event/map names, quests, item/enemy/skill names and descriptions). Places already holding the new text are not changed again. The result lists hits per place. To give many records each its own new name (a theme rewrite), use bulk_edit_database patches — one call per collection — not one replace per word.", en: true, p: { find: "Exact text to find.", replace: "New text.", scope: "all (default: names and database too) | dialogue (event command text only).", match: "contains (default: every occurrence inside text) | exact (only fields whose whole text equals find — renames one name without touching longer names that contain it).", mapIds: "Only these maps (omit = all).", dryRun: "true = count only, change nothing." } },
  upsert_state: { d: "Create or update a status ailment (State) record: maxTurns, hpDamagePercentPerTurn, damageTypeRates." },
  author_boss_phases: { d: "Declare boss phases: each phase = 'HP ≤ x%' trigger + lines, animation, buffs, heal, hidden enemy, switch — compiled to one-time battle pages." },
  plan_opening: { d: "Design the opening: bible + shots (events, framing, continuity, first action). Applying is separate." },
  get_animatic_capabilities: { d: "Read the opening animatic contract (timeline, layers, camera, cues) with examples." },
  configure_opening_entry: { d: "Where the opening plays: after New Game, before the first title, or as the title idle demo. Shots are kept." },
  upsert_opening_layer: { d: "Add or replace an opening layer (picture, actor, text, shape, particles). Contract: get_animatic_capabilities." },
  animate_opening_camera: { d: "Change the opening camera position, zoom, rotation, keys or shake (other properties kept)." },
  animate_opening_layer: { d: "Replace the key array of one property of an opening layer (other tracks kept)." },
  set_opening_transition: { d: "Shot entry: cut | fade | wipe | iris | flash, and letterbox." },
  upsert_opening_audio_cue: { d: "Add or replace a timed sound/music cue in the opening (overall BGM kept)." },
  set_title_screen: { d: "Update the title screen: title, menu, display, audio, background layers, particles (stars), runners, PRESS START gate, entrance effects. Creates it if missing." },
  configure_npc_patrol: { d: "Set how an existing NPC moves. type:'random' = wander around its spot, type:'fixed' = stand still — any NPC, every page that shows it; lines, conditions and position stay. directions:[…] = a safe closed patrol route (single-page talk-only villager, or a chaser)." },
  recommend_bgm: { d: "Pick BGM candidates for a mood/scene query, with full descriptions per candidate." },
  store_find_music: {
    d: "Find tracks in the asset-store music packs by scene, genre and mood (each track was listened to and described: genre, scene, mood, tempo, loop). Use it when the project's own tracks (recommend_bgm) do not fit, especially for a genre (Joseon, wuxia, horror, 16-bit retro, piano…). If the user names a game («크로노트리거 느낌»), put the name in query as written — the tool turns it into how it sounds; do not invent a genre. Never call a track that game's track («a track with that feel»). Candidates come in score order; the first has recommended:true and why — use it unless the user picked another (fallback:true = a stand-in outside the game's style). autoInstall:true (default) = install the recommended track with store_install{slug, assetIds:[assetId]} and assign it with set_game_audio without asking. false = the user turned on «ask first»: a preview card appears — do not install, end this turn.",
    p: { scene: "Scene the track plays: town (town, shop, interior incl. gallery/mansion) | field (field, world map) | dungeon | battle | boss | victory (short fanfare) | sad | tense (tension, stealth, horror) | chase (a chaser is after you; assign with set_game_audio role:'chase') | title | ending. Empty = guessed from the request.", query: "The user's words as written (keep game or series names) + this game's genre words (e.g. 조선, 무협, fantasy, horror, monster, modern, SF, 16-bit, piano — if the user gave none, guess from the title, map names or tracks already used).", mood: "Mood (e.g. peaceful, tense, grand, lonely, upbeat).", need: "One line shown on the card (e.g. «background music for Beodeul village»).", limit: "Number of candidates (default 4, max 6)." },
  },
  store_search: {
    d: "Search the OPRN asset store for character, face, tileset/object, battler, picture, animation, or pack items (for music use store_find_music; for sound effects use store_find_sound). Allowed proactively when store auto-search is ON (default), or when the user explicitly asks for the store.",
    p: { query: "Short search words from the user's request.", kind: "Narrow by kind: tileset | character | face | battler | picture | music | sound | animation | pack.", aiReadyOnly: "True to return only pack-grade items with structured metadata.", userAsked: "True if the user explicitly asked to search the store (works even if auto-search is OFF)." },
  },
  store_install: { d: "Install a store product (slug) into this project — characters, faces, object kits, tilesets, battlers, music, sound effects or animations. Returns installed ids (including characters, objects, tilesets, resourceIds) ready to use right away." },
  set_game_audio: { d: "Attach real audio resources: title, opening, field, battle, victory/defeat, menu SE, per-map BGM (role:maps + mapIds), boss battles." },
  place_door: { d: "Draw a door tile on a wall cell (refused if the cell is not a wall or the chipset has no door material by that name). Only for the door picture — linking two maps is create_transfer_pair, which works without it. Use the returned transferEndpoint with create_transfer_pair." },
  set_factions: { d: "Define factions and their attitudes (-2 worst enemy … 2 ally); visible enemies of hostile factions fight each other." },
  add_battle_guest: { d: "A battle guest: on a condition (boss HP %, round, switch) an actor joins this battle only, fights automatically and leaves afterwards." },
  list_combo_techs: { d: "List combo techs (dual/triple/quad): participants, cost shares, unlock conditions, staging, whether the current party has them." },
  upsert_combo_tech: { d: "Create or update a combo tech (2–4 participants, Chrono Trigger style)." },
  list_dialogue: { d: "List the game's lines one per row (id, hash, speaker, text, place, window lines) — first step of a polish pass." },
  get_dialogue_context: { d: "Context of one line: neighbouring lines, speaker voice note, style rules, window fit, pending suggestions." },
  rewrite_dialogue: { d: "Rewrite many lines at once: edits [{ref|id, hash, text, reason}] (max 80)." },
  set_speaker_voice: { d: "Save one speaker's voice note (empty note clears it)." },
  get_story_outline: { d: "Whole-story map in story order: acts → chapters (places) → scenes, ordered by conditions, autoruns and transfers." },
  read_story_script: { d: "Read scenes like a script: header (place, trigger, conditions), 'Speaker: line', [actions], [choices], {branches}." },
  set_scene_summaries: { d: "Save one-line scene summaries (empty clears; 60 per call)." },
  add_street_walkers: { d: "Place pedestrians who walk between stops along sidewalks and crossings (commuters, students, shoppers)." },
  resize_map: { d: "Resize a map (top-left anchored; growth repeats edge ground; max 1024×1024). Use ONLY when asked or a composer requires a larger map; refused if events fall outside." },
  create_map: { d: "Create a new blank grass map (max 1024×1024); BGM is chosen from the map name." },
  author_world_map: { d: "Build an overworld (ocean, continents, snow, desert, forests, mountains, town and dungeon entrances). Marks it as a world map: half walk speed, world-map BGM, minimap. Use this for a world map. name and seed are optional." },
  compose_modern_city_street: { d: "Compose a whole Tokyo-style modern_city street map (roads, sidewalks, crossings, building blocks) from a seed." },
  link_modern_city_interior: { d: "Link a modern_city street building door with an existing interior map (two-way transfer)." },
  set_map_properties: {
    d: "Set map properties: name, tileset, characterScale, encounters, BGM (bgm), background/parallax (background.preset), battle background (battleBackground), save/escape limits (flags:{disableSave:true}; disableSave:true at the top level works too), minimap, weather, zoom, loop.",
    p: { zoom: "Per-map camera zoom (1 = project default). Only if asked or to fix a small-room void; integer 1–2 on ≤540p (never fractional or ≥3)." },
  },
  set_game_over: { d: "Set the defeat flow: classic | horror | blackout, return position, title/body/button text and background." },
  set_vn_look: { d: "Visual-novel/romance dialogue window skin ONLY (overrides dialogue.style via CSS). For RPG/adventure/horror/SF use write_blueprint{look} or set_project_settings{dialogue:{style}}." },
  configure_field_menu: { d: "Author the ESC menu: items, order, labels and window style (preset story|collector|romance|custom)." },
  // onTouch(닿았을 때 도는 장면 — 죽이지 않는 추격자, 9천 자)는 내놓지 않는다: 흔한 길은 killOnTouch 와 caughtPenalty 다.
  make_chase_scene: {
    d: "Place something that chases the player in real time (walks around obstacles): {mapId, chaser:{at:{x,y}, graphic:{query:'ghost'}, speed?, sightRange?}, killOnTouch:true} — touching it is game over (caughtText = the one line shown first). It starts chasing only after a switch turns on with activateSwitch:'sw_…' (turn that switch on in the event that wakes it, e.g. picking up the key). hidingSpots:[{x,y}] turns the furniture on those cells into real hiding places; safeZone:{x,y,w,h} is a few cells where the player cannot be caught; with killOnTouch a checkpoint at this map's entrance is added, so the player restarts there, not at the title (checkpointOnEntry:false turns that off). Caught without dying = caughtPenalty{text, sendTo:{mapId,x,y}}.",
    p: { chaser: "{at:{x,y}, graphic:{query} or {selectionId} from list_npc_graphics, speed?, sightRange?}.", activateSwitch: "Switch id that wakes the chaser (created if missing). Omit = chases from the start.", hidingSpots: "Cells of wardrobes/beds/lockers to hide in: [{x,y,mapId?}].", pursuit: "{scope:'map'|'connected', doorDelayMs, searchMs, onLost:'wait'|'return'} — how long it searches and whether it follows through doors.", caughtPenalty: "Instead of game over: {text, troopId? (forced battle), sendTo:{mapId,x,y}}." },
    hide: ["onTouch"],
  },
  configure_object_behavior: { d: "Turn an existing event into something the player can push (kind:'pushable' — pressing the action key at it pushes it one cell away) or hide inside (kind:'hiding' — examining it hides the player from chasers): {mapId, eventId, kind}. The event must already show a picture (a rock, crate, wardrobe — add_event or place it first). pageId omitted = its first page. kind:'none' undoes it. Do not fake pushing or hiding with dialogue lines.", p: { pageId: "Page id; omit = the event's first page." } },
  make_horror_loop: { d: "Place a Witch's-House-style trap + checkpoint (+ optional chaser) loop in one call." },
  set_lighting_volume: { d: "Darkness and lights for a map or area: ambient (0 = bright, 0.8–0.9 dark) and sources (e.g. a flashlight at the player)." },
  set_life_flower: { d: "Ib-style 'petals = life' system in one call: life variable, petal HUD, damage common event (flash, shake, −1, game over at 0)." },
  // onSolve.beats(풀었을 때 장면, 8천 자)는 내놓지 않는다 — 풀림은 message·setSwitch·giveItems 로 적고 장면은 그 스위치를 읽는 이벤트가 맡는다.
  compile_puzzle: {
    d: "Build one puzzle device as events. kind:'password' = a code lock at {x,y}: {mapId, puzzleId, kind:'password', at:{x,y}, name, answer, prompt?, onSolve:{message?, giveItems?:[itemId], setSwitch?}} — a 1–6 digit answer is typed on a number pad, letters are picked one at a time; a wrong code shows wrongMessage. Put it on a cell that shows a safe/chest/panel (a bare cell only sparkles). kind:'item-gate' = needs an item: {at, requiredItemId, consumeItem?, lockedMessage, unlockedMessage, blocking:true for a door or chain}. kind:'switch-sequence' = press nodes:[{at,name}] in order:[index…]. kind:'push-switches' = plates:[{at}] that pushed objects must cover. Never put the answer in prompt or name; onSolve.setSwitch is the switch other events read to open a door.",
    p: { onSolve: "What solving does: {message?, giveItems?:[existing item ids], setSwitch?: switch id turned on}.", at: "Cell of the device {x,y} (password, item-gate).", answer: "password: the code.", blocking: "item-gate: true = blocks the cell until solved (door, chain).", wrongMessage: "password: line on a wrong code.", nodes: "switch-sequence: [{at:{x,y}, name?}].", plates: "push-switches: [{at:{x,y}, name?}]." },
    hide: ["onSolve.beats"],
  },
  make_gallery_room: { d: "Assemble an Ib-style gallery/examine room: N examine spots + an item-gate or switch-sequence puzzle + optional ending switch." },
  fill_region: { d: "Fill a rect or path with a material (tile label, e.g. '연못' emerald pond / '강' crystal azure / '호수' cobalt lake / '샘물' spring mint / '노을' sunset amber / '달빛' moonlit indigo / '온천' milky onsen / '빙하' glacial ice / '늪' forest marsh / '별빛' starlight spring / '벚꽃 못' sakura pond / '바다' tropical reef / '운하' stone canal / '잔디' grass). On beodeul_city, natural waters automatically graft 8-frame seamless ripples + curved ground-matched shoreline banks and depth bands. shape:'ellipse'|'circle' optional." },
  store_game_reviews: { d: "Read player reviews of this game on the store: summary labels, recent reviews, complaint topics." },
  store_review_reply: { d: "Show an edit card with a reply to one review; the user posts it (this tool posts nothing)." },
  store_game_changes: { d: "Read material for an update post: changes against the store version, script changes, next version number, picture paths." },
  store_game_post: { d: "Show a suggestion card for a store news post (title, markdown body); the user posts it." },
  lint_dialogue: {
    d: "Run the polish linter (general-good-writing polish-lint, fiction profile, local rules, no judge model) over game text — dialogue, captions, choices, item descriptions, quests, ending text — and get per-sentence hits (translationese, model-speak, «not A but B» reframes, metaphor nouns, em dash / middle dot symbols, one-line summaries…). Call it after writing or rewriting lines; read read_assistant_skill{id:'dialogue-polish'} first. Give new text in texts, or pick lines in the game with lineIds (from list_dialogue), mapId, eventId or speaker. Changes nothing — fix with rewrite_dialogue (pass id and hash).",
    p: { texts: "Text to check (one item = one line). When given, lines in the game are not read.", lineIds: "Line ids from list_dialogue.", mapId: "Only this map's event text.", eventId: "Only text of this event (map event, common event or troop) id.", speaker: "Only this speaker's lines.", lang: "Text language. Omit = the linter decides." },
  },
  read_assistant_skill: {
    d: "Read an assistant skill (6000 characters at a time; continue with nextOffset). Before making or fixing story scenes, events, cutscenes, NPC entrances/exits, doors and transfers, stairs, dialogue windows, map BGM, vehicles or battle balance, read id:'game-scene-polish' once to the end (mistakes people fixed by hand in three demos, and how to check). Before writing or fixing dialogue, captions, choices or descriptions, read id:'dialogue-polish'. Before generating custom character busts/faces, read id:'face-gen'. Read a skill's sub-documents one at a time with part (the result's parts lists them). Fixed text — do not call it again in the same turn.",
    p: { id: "Skill id (list_assistant_skills), e.g. face-gen, game-scene-polish, dialogue-polish.", part: "Read one sub-document (references) of the skill. The list is the result's parts or the table in the skill body, e.g. dialogue-polish ko/README.", offset: "Start offset (nextOffset from the previous read)." },
  },
  upsert_character_appearance: {
    d: "Create or select a character appearance record without drawing art. Prefer calling generate_character_appearance directly (one-step create + generate + link actors).",
    p: { appearanceId: "Existing appearance id; omit with name to create a new record.", name: "Character name.", description: "Visual appearance brief (age, gender, hair, eyes, outfit, accessories).", charset: "Optional walk chip {resourceId, characterIndex} used as portrait reference.", actorIds: "Actor ids to link via appearanceId." },
  },
  generate_character_appearance: {
    d: "Generate a custom character bust portrait (slot:'bust', default 144px high-density pixel art 'pixel-hd' or 256px smooth illustration 'smooth') or face portrait (slot:'face') and attach it in one call (see skill 'face-gen'). Don't force ill-fitting bundled faces on key cast or user-described looks — create custom portraits directly here. Omit appearanceId with name to create the appearance automatically, pass actorIds to link actors, pass expressions (e.g. ['neutral','happy','sad','angry','surprised']) for a consistent expression set, and pass replace:true to redraw an existing slot.",
    p: { appearanceId: "Existing appearance id; omit with name to create automatically.", name: "Character name.", description: "Detailed visual brief: gender/age/species, hair & eye colors, upper outfit, signature accessories, expression.", slot: "'bust' (dialogue bust, recommended) or 'face' (dialogue face slot). Default 'face'.", portraitStyle: "'pixel-hd' (default, 144px crisp high-density pixel art matching pixel maps) or 'smooth' (256px smooth illustration).", expressions: "Consistent expression list, e.g. ['neutral','happy','sad','angry','surprised'].", charset: "Optional existing walk chip {resourceId, characterIndex} to match colors/outfit.", actorIds: "Actor ids to link immediately via appearanceId.", replace: "true = replace an already occupied portrait/expression slot with the newly generated art." },
  },
  set_map_door: {
    d: "Record how one door on a map opens (kind) and its size — the runtime opens the whole door picture (several cells) that way. kind: auto (glass sliding door of a convenience store, station or lobby — opens as you approach, closes when you leave) | swing (single hinged door, 1×1 or 1×2) | double (two leaves — castle gate, main gate, church door, 2×1 or 2×2) | slide (hand-opened sliding / lattice / paper door) | shutter (rolls up) | none (passage or arch, no leaf, no effect) | detect (same as omitted — infer kind and size from the picture labels or kit parts). x,y = any cell of the door picture or the cell right below it (the transfer cell). link_jp_city_interior, create_transfer_pair and link_maps record auto/slide/shutter/double doors themselves — use this to correct a wrong result (e.g. a plain door opening as an automatic door). Doors with an open-picture pair (dungeon doors) open with that picture without this.",
    p: { mapId: "Map id. Omit = the current map.", x: "Door picture cell or the cell in front of it, x.", y: "Door picture cell or the cell in front of it, y.", kind: "Door kind. Omit or detect = infer from the picture.", width: "Door picture width in cells. Omit = inferred.", height: "Door picture height in cells. Omit = inferred (2 if the cell above is wall).", hinge: "Single swing door hinge side. Omit = left.", chime: "Automatic door: shop entry chime when the hero opens it.", openSe: "Opening sound resource id (omit = the kind's default).", closeSe: "Closing sound resource id (automatic door).", widenTrigger: "Widen the transfer trigger to the door width for wide doors. Default true." },
  },
  read_tileset_reference: { d: "Read one tileset reference document (all pages and images) for a purpose before laying those tiles." },
  list_tileset_references: { d: "List the reference purposes and documents of a tileset." },
  // 영어 사본이 없어 v2 의 영어 지시문 사이에 한국어 설명 그대로 실리던 넷(assistant-prompt-review F9, 2026-11-23 실측: 필요할 때 싣는 178개 중 4개).
  tile_erase: {
    d: "Clear a rectangle (v3). layer: both (default, the whole cell: layers 1-4 and shadow) / all (= both) / lower=1 (restore layer-1 ground, empty layer 2) / upper=3 (layers 3-4) / 2 / 4 / shadow (that layer only). Upper layers become empty; the lower layer is restored to walkable ground seen on this map. kind: all (default, empty the whole rect) / market (removes only market tiles, keeps houses/roads/grass). Inside a drag-selected region, pass includeHouses:true to cleanly demolish an existing completed house (including its roof ridge and house-protection metadata) before placing a replacement building; existing interior door transfers are returned in data.preservedDoorTransfers so you can re-link them without creating a duplicate interior map.",
    p: { includeHouses: "Set true ONLY inside a drag-selected region to demolish existing protected houses overlapping rect and restore ground tiles before replacing them." },
  },
  link_jp_city_interior: {
    d: "Link a jp_city street building's door and an interior map with a two-way transfer. The way in sits on the street door cell(s) (the blocked door picture, every cell of a wide door) and fires only when the player walks into the door from the cell in front (standing there is not enough: the door opens and the player steps into the doorway first). The way out is a step-on pad on the exit gap in the interior's bottom row; leaving puts the player on the street cell in front of the door, facing away. door = the door cell (data.doors from build_jp_city_building, or for a stamped jp-bldg kit its top-left + the entrance part dx,dy); the access cell right below the door also works. Interior: place = a registered place id (e.g. jp-city-apartment-1k-12x13, jp-city-house-interior-21x15; jp-city-...-interior or shop places from read_region_reference) imports it as a new map (one map per floor, linked on floor 1), or interiorMapId = an interior map already imported or built (jp_city rooms from build_hand_interior_room too). Interior maps move under the street map in the map list. Do not call create_transfer_pair as well. Refused if another event sits on the door or the cell in front (replace:true replaces it and removes the old front pad). Interior exit = one run of 1-4 walkable cells in the bottom row (5+ = interior-exit-too-wide, two runs = interior-exit-ambiguous: block the others; none = no-interior-exit; an event already there = exit-event-exists). Arrival = the first of: above the gap centre, above each gap cell, two cells up, that is not an event or exit and reaches at least half the interior on foot. replace:true replaces only this door's and this exit's events (pads paired with other maps stay; delete them on that map). On error everything, the place import included, is rolled back. Multi-floor places link on floor 1 only (stairs between floors already exist).",
  },
  list_map_locations: { d: "Return every named location (an area a person named) on a map. When the user names a place ('광장', '북쪽 숲'), get its rectangle here instead of asking for coordinates. The town builder's design record (layoutPlan.regions) is a different layer: read it with find_layout_regions." },
  place_field_obstacle: {
    d: "Build a Pokemon-style field-move gate (HM) in one call: a blocking rock, vine tree, water, waterfall or dark area. It makes the blocking terrain (real chipset tiles), a transparent examine event (a hint if nobody knows the move, a 'use it?' prompt if the party does), the field skill (created with an original name and unforgettable if missing) with its common event (opens only this obstacle), and a machine item (in monster-party games it teaches party monsters). It opens when any party member (actor or monster) knows requiresSkillId (partyKnowsSkill). Give the blocked path cell (x,y): rock/tree = a walkable path cell (rock or vine tiles block it; one cell by default; on a wide road use span or fullWidth:true to close the whole width, a single cell returns data.bypass:true with the span needed); water/waterfall = start on a blocked water or waterfall cell and go length cells in direction (the move lays a bridge or stepping stones); dark = a walkable cell (the whole map darkens by darkness; give the cells that really block in blockCells; it lights up and opens when the move is used, a party that knows it enters, or litSwitchId turns on). Teaching the move: give giverX,giverY and the tool also places a move-book chest on a cell reached before the obstacle; otherwise make an NPC or chest give data.itemId (the machine) with changeItem (place_chest or upsert_event). The auto play check (qa:game check) follows that line, learns the move and uses it at the obstacle. To limit which species can learn it use define_monster_species.machineSkillIds. Story gating: requiresBadge (campaign badge number) or requiresSwitchId makes the move work only once that badge or switch is held (examining or using it from the menu only shows a hint). openEffect{particles,se,durationMs,text} = per-cell particles, sound and wait before the terrain changes (e.g. melting ice with particles:[fire,smoke]). gap (jump a gap, pole vault): (x,y) = the walkable edge cell right before a 1-2 cell blocked gap (ice crack, chasm); direction and length (1..2) are detected when omitted. It changes no terrain and lays no bridge: examine events (id, id_far) go on both edge cells; if requiresActorId is in the party and/or someone knows requiresSkillId the player is asked to jump and the hero leaps across in a high arc with a whoosh and landing dust (same on the way back); otherwise a hint line. With neither given a default skill skill_field_vault (pole vault) is created. gap's machine default is none. Not for: puzzle or key doors (compile_puzzle), pushable boulders (place_pushable), a path guarded by a battle (place_battle_blocker).",
  },
  // ── JRPG 가 아닌 게임의 장치(2026-11-11, openwiki/assistant-v2-genre-tools.md) — 풀에만 두고(toolGroups.ts V2_GENRE_TOOLS) 작은 일의 주제가 맞을 때 처음부터 싣는다 ──
  place_trap: {
    d: "Place an instant-death trap: at:{x,y} or cells:[{x,y}…]; trigger:'touch' (stepping on it kills) or 'action' (examining it kills); message = the line shown as the player dies. respawnCheckpoint:true adds a checkpoint at this map's entrance, so the player restarts there (items and switches kept) instead of at the title. The trap is invisible unless graphic is given — put it on a cell that looks dangerous (spikes, pit, thorns) or give graphic{query}.",
    p: { graphic: "Optional picture: {query:'spikes'} or {selectionId} from list_npc_graphics. Omit = invisible.", cells: "Several trap cells [{x,y}…].", at: "One trap cell {x,y}." },
  },
  lock_door: {
    d: "Lock an existing door (the transfer made by create_transfer_pair or a place builder) until a condition holds: {mapId, x, y (the door cell or the cell in front), unlockWhen, lockedText}. unlockWhen is ONE of {itemId} (the player holds that item — a key), {switchId}, {storyFlagId}, {variableId, op, value}, {timePhase} (needs the time system). Several needed together (a key and three pages) = unlockWhenAny:[[{itemId:'a'},{itemId:'b'}]]; either-or = unlockWhenAny:[[…],[…]]. While locked the player reads lockedText and steps back. Calling again replaces the lock; unlock:true removes it. No door there yet → create_transfer_pair first.",
    p: { unlockWhen: "One condition: {itemId} | {switchId} | {storyFlagId} | {variableId, op, value} | {timePhase}.", unlockWhenAny: "OR of AND-lists: [[cond, cond], [cond]]. Not together with unlockWhen.", lockedText: "Line shown while locked (required unless unlock:true).", speaker: "Speaker of lockedText (omit = narration).", stepBack: "false = do not push the player back a step.", unlock: "true = remove the lock." },
  },
  place_storage_chest: {
    d: "Place a storage chest: examining it opens the deposit/withdraw window every time, and what is stored is saved (a farm shed box, a warehouse, a vault). {mapId, x, y, name?, displayName?}. A one-time reward chest is place_chest.",
    p: { chestId: "Storage key; omit = its own. Chests with the same chestId share contents.", template: "farm (default) | warehouse | vault.", displayName: "Title shown in the storage window." },
  },
  create_farm_plot: {
    d: "Mark a rectangle of an existing map as a field the player can till with a hoe and plant seeds in: {mapId, area:{x,y,w,h}}. It only declares the tillable cells — no tile changes, tilled soil is drawn during play — so no place rebuild is needed. Put it on open grass or dirt (find_empty_ground); one field is about 3×2 to 8×5, call again for another. To farm, the player also needs a hoe item (upsert_item{item:{…, farmTool:'hoe'}}) and a crop (define_crop).",
    p: { area: "{x,y,w,h} — walkable open cells only." },
  },
  define_crop: {
    d: "Create or update a crop: {crop:{id, name, seedItemId, harvestItemId, stages:[{days}…], harvestCount?}}. Planting uses one seed; the stage days add up to the growing time (grows 3 days = stages:[{days:1},{days:2}]); then it yields harvestItemId × harvestCount. Create both items first with upsert_item (the seed has type:'seed'). seasons omitted = grows all year. regrow:{days} = harvest again without replanting.",
    p: { crop: "Crop record (existing id: only the sent fields change).", "crop.seasons": "spring | summer | fall | winter. Omit = all four.", "crop.stages[].days": "Days this growth stage takes." },
  },
  upsert_fish_species: { d: "Create or update a kind of fish: {fish:{id, name, itemId}} — itemId is the item the player receives when it bites (upsert_item first). Then list it in a fishing spot with configure_fishing." },
  configure_fishing: {
    d: "Turn fishing on and set where it works: {spots:[{id, mapId, area:{x,y,w,h}, catches:[{fishId, weight?}]}]}. area = the water cells of that spot; catches = fish from upsert_fish_species (empty = nothing bites). A sent spot replaces the spot with the same id; others stay. Order: upsert_item (the fish item) → upsert_fish_species → configure_fishing.",
    p: { spots: "Fishing spots.", "spots[].area": "Water cells {x,y,w,h}.", "spots[].catches": "What bites: [{fishId, weight?, seasons?, timePhases?}].", replaceSpots: "true = drop all existing spots first." },
  },
  set_deadline_ending: {
    d: "End the game after N days: when day `days` ends, the first matching tier's ending runs. {days, tiers:[{endingId, friendshipAtLeast?, characterId?}…]} — list tiers from the highest affection down; the last tier has no friendshipAtLeast (the default ending). A plain «the game ends after 7 days» = tiers:[{endingId}]. Endings must exist first (define_ending; their conditions may be []). characterId = whose affection is read ('*' = whoever is highest). Turns the time system on if it is off. Calling again updates it.",
    p: { days: "Day count (≥1); the start day is day 1.", tiers: "Top to bottom, first match wins.", "tiers[].friendshipAtLeast": "Affection needed; omit on the last tier.", characterId: "Default person whose affection is read ('*' = highest)." },
  },
  set_dialogue_system: {
    d: "Reading aids for the dialogue window: backlog (a log of past lines the player can open), auto-advance, skip, hide-window. {backlog:true}, {auto:true}, {skip:true}, {hideButton:true} turn each on or off; preset:'romance' turns all four on; defaults:{textSpeed, autoSpeed, skipScope:'read'|'all', windowOpacity} are the starting settings. Only the given fields change.",
    p: { backlogLimit: "Lines kept in the backlog, 20–500 (default 100).", language: "Language of the button/backlog labels (game text is not translated)." },
  },
  set_action_combat: {
    d: "Make a map fight in real time: {enabled:true, mapId} — on that map the player swings, dodges and guards on the field instead of entering the turn-based battle screen. Then add enemies with make_action_enemy. hearts/stamina:true show those HUD gauges; enemyHpBars: always | damaged | never. Without mapId only the global settings change.",
  },
  make_action_enemy: {
    d: "Give an enemy real-time behaviour and release it on a map, in one call: {enemyId (an existing enemy — get_database_records{collection:'enemies'}), actionProfile:{contactDamage, aggroRange, attack:{kind:'melee'|'projectile'|'dash', windupMs, recoverMs, damage, range}}, spawnMode:'add', spawn:{mapId, area:{x,y,w,h}, maxAlive, chase:true}}. maxAlive = how many roam the area at once; chase:true = they run at the player. The troop is made for you and the map is switched to action combat if it was not. A brand-new enemy also needs name and monsterResourceId (list_resources{kind:'monster'}). Change a spawn later with spawnMode:'update' + spawn.id.",
    p: { "spawn.area": "Open walkable rectangle {x,y,w,h} the enemies roam.", "spawn.maxAlive": "How many are alive at once.", "spawn.respawnSec": "Seconds until a defeated one returns (omit = default).", "spawn.troopId": "Omit — a one-enemy troop is created.", "actionProfile.attack": "{kind, windupMs (telegraph), recoverMs, damage, range (cells)}.", monsterResourceId: "Picture for a NEW enemy (list_resources).", appearanceTags: "For a new picture: identity tags of that resource." },
    hide: ["actionProfile.extraAttacks", "spawn.graphic"],
  },
  configure_monster_system: {
    d: "Turn monster collecting on: {enabled:true} adds the «capture» command to battles. battleParty:true = the player's monsters fight (monster-trainer style); capture:false = monster battles without capturing; presentation:'collector' = collector menu and HUD; rules:'gen1' = face-off battle rules and return-to-centre on defeat. Turning it on also limits new maps to the monster chipset family. enabled:false removes all of it.",
    p: { shinyRate: "1/N chance of an alternate-colour monster (0 = off).", boxNames: "Storage box names, first box first.", statRules: "{natures?, evs?} optional stat depth." },
  },
  give_starter_monsters: {
    d: "Create the «choose your first monster» event: {speciesIds:[three species ids], actorEvent:{mapId, x, y, name}}. Talking to it shows each monster, asks to confirm (No goes back to the list), gives the chosen one and never offers again. Species ids: get_database_records{collection:'monsterSpecies'}.",
    p: { speciesIds: "Species to choose from (usually three).", actorEvent: "{mapId, x, y, name} of the event that offers them (omit = on the start map)." },
  },
  place_trainer: {
    d: "Place a trainer who battles on sight: when the player steps into the trainer's line of sight (sightRange cells, blocked by walls) a «!» pops up, the trainer walks over, says `before` and the battle starts; after a win they say `after`, give rewardGold/rewardItems and never challenge again (talking offers a rematch). The party is team:[{speciesId, level}] (1–6; enemies and troop are created) or an existing troopId. facing omitted = the longest straight corridor. Refused on doorways, within 2 cells of the start, or when the sight line reaches an entrance. Not for wild monsters (place_field_enemy) or bosses you talk to (place_battle_blocker).",
    p: { team: "[{speciesId, level}] 1–6 monsters. Either team or troopId.", sightRange: "Sight length in cells, 2–8 (default 4).", before: "Line before the battle.", after: "Line after the player wins.", rewardGold: "Prize money.", winSwitchId: "Switch turned on by the win (omit = created) — use it to open a gate.", graphic: "Omit = a trainer sprite is chosen." },
  },
  set_npc_affection: {
    d: "Add an affection (romance/trust) device to an existing NPC event in ONE call — its current lines, inn, shop stay and run after it. {mapId, eventId, talkGain?, gifts?, milestones?, confess?}. talkGain:1 = +1 each time the player talks. gifts:[{itemId (id or name), gain, lines}] = only while the player holds that item a «give / never mind» choice appears; giving takes one and adds gain. milestones:[{atLeast, lines}] = at that affection the NPC says these lines first (highest reached only). confess:{atLeast, refuseLines, acceptLines?, endingId?, switchId?} = a «talk / confess» choice: confessing is refused below atLeast and accepted (lines, switch, ending) from it; talkGain then counts only on «talk». Calling again on the same event replaces the whole affection part, so repeat what you still want. Affection is stored under npcKey (returned); read it elsewhere with {kind:'friendshipAtLeast', npcKey, value}.",
    p: { npcKey: "Key the affection is stored under. Omit = the event's characterId, else its id.", talkGain: "Affection per talk (default 0 = talking gives none).", gifts: "[{itemId, gain (default 1), lines}].", milestones: "[{atLeast, lines}] — new lines once affection ≥ atLeast.", confess: "{atLeast, label?, talkLabel?, acceptLines?, refuseLines?, endingId? (define_ending first), switchId?}.", speaker: "Speaker name of the added lines (omit = the name this page already uses).", pageIndex: "One page only (omit = every page the player talks to)." },
  },
  set_present_reactions: {
    d: "Let the player show a held item to an existing event (present evidence, show a letter) in ONE call: after its usual lines an inventory list opens; {mapId, eventId, reactions:[{itemId (id or name), lines, switchId?, consume?}], otherLines}. Showing a listed item says its lines (and turns switchId on); any other item says otherLines; with nothing to show, or on cancel, nothing happens. Existing lines stay. Calling again replaces only this part.",
    p: { reactions: "[{itemId, lines, switchId? (turned on — a confession, a clue), consume? (true = takes one)}].", otherLines: "Lines for an item that is not listed.", onlyListed: "true = the list shows only the reacting items (default false: the whole inventory, so a wrong item can be shown).", position: "'after' the usual lines (default) or 'before'.", prompt: "Text above the list.", speaker: "Speaker name of the added lines (omit = the name this page already uses).", pageIndex: "One page only (omit = every page the player talks to)." },
  },
  set_time_limit: {
    d: "A countdown on one map in ONE call: {mapId, seconds}. Entering the map starts an on-screen timer; at 0 the game is over — or endingId runs. stopSwitchId = a switch that stops the timer when another event turns it on (the key was found, the exit was reached). Builds two hidden events; calling again for the same map rebuilds them. Not for a collapsing-floor escape (make_timed_escape) or a day-count deadline (set_deadline_ending).",
    p: { seconds: "5–3600.", endingId: "Ending at 0 (define_ending first). Omit = game over.", expireLines: "Lines shown at 0.", startLines: "Lines shown as the timer starts.", stopSwitchId: "Switch that stops the timer when turned on.", timerId: "timer1 (default) or timer2." },
  },
  add_hud_gauge: {
    d: "A number shown on screen as a gauge (hunger, oxygen, reputation, pieces found) in ONE call: {label, initial, max} creates the variable with its starting value and adds one HUD widget; the rest of the HUD stays. Change the value in events with {kind:'setVariable', variableId, op:'+='|'-=', value} (variableId is returned). Calling again with the same variableId edits that gauge. A petal/heart life that ends the game at 0 = set_life_flower.",
    p: { label: "Name on the gauge (also the variable name).", initial: "Value at game start (default = max).", max: "Full gauge (default 100).", variableId: "Use this variable; omit = a new one.", shape: "bar (default), vertical, hearts, ring, number.", anchor: "Screen corner (default top-left, below what is already there).", color: "#rrggbb." },
  },
  manage_flag_slot: {
    d: "Add (or delete) a named switch or variable with its starting value: {action:'add', kind:'variable', id:'var_hunger', name:'Hunger', variableValue:10}. Use it for a counter or gauge that must start above 0 (events change it with setVariable; to show it on screen as a gauge use add_hud_gauge instead). delete works only when nothing uses it.",
  },
  // ── TypeScript event scripts (registry text is already English; these are the short v2 copies) ──
  get_script_api: { d: "The full typed game API (.d.ts with this project's ids as literal types). Rarely needed: the API reference is in the instructions; call it only when unsure of a project id." },
  check_script: { d: "Type-check TypeScript without changing anything. Not needed before author_script/edit_script — they compile and reject with the same diagnostics." },
  author_script: { d: "Insert a small `script` command (TypeScript, game API) among an event's commands — only for what commands express badly: a formula, a loop over a list, an ordered-sequence check, a timer. Keep it 1-3 lines with one job; write the result to a variable or switch and let the surrounding commands read it (\\V[var_id], forks). ONE call: compiles (errors change nothing; fix the listed lines and retry), stores explain and runs each example on a copy, returning the state changes — no check_script or dry_run_script afterwards. Several fragments: scripts:[…] (each item written or rejected on its own)." },
  edit_script: { d: "Replace the source of an existing script command (commandPath or name). Recompiles (errors change nothing) and re-runs the given or stored examples in the same call. Pass explain again if the behaviour changed." },
  dry_run_script: { d: "Run a script or a whole page headless on a copy with scripted answers and preset state. author_script/edit_script already run their examples — use only for an extra situation or a whole page." },
  read_event_as_script: { d: "Read an event page's commands as TypeScript (game API; other commands as game.cmd JSON). Read-only." },
  write_event_as_script: { d: "Replace a page's whole command list with one compiled script. Needs confirm:true; read the page first." },
  write_script_as_commands: { d: "Replace one script command with the ordinary event commands it is exactly equivalent to. Needs confirm:true; refuses (nothing changes) when the script uses formulas, locals, arrays, other loops, functions, imports, computed ids or random." },
  upsert_script_module: { d: "Create or replace a shared script module imported as \"@lib/<id>\". Compiles first." },
  list_script_modules: { d: "List shared script modules (@lib/<id>) and their exports." },
  // ── 자료집 전체(2026-11-16 db-review) — 풀에만 두고 load_tools 로 싣는다. en:true = 한국어 칸 설명을 걷는다 ──
  delete_database_record: { en: true, d: "Delete one database record (any collection, also commonEvents). id = record id, its exact name, or its list number (\"3\" = #3 as shown in the editor). A record still in use is not deleted: the refusal lists every place that uses it. clearReferences:true deletes it and removes those references (list entries, map keys, optional fields) in the same call, listing each one removed. Required fields (an actor's class) and event commands/conditions are never cleared — point them elsewhere first.", p: { id: "Record id, exact name, or list number.", clearReferences: "true = also remove the list entries and optional fields that point at it (each is reported)." } },
  duplicate_database_record: { en: true, d: "Copy one database record with every field (any collection, also commonEvents). id = id, exact name or list number. newId optional (a free id is made). Then change the copy with its upsert tool.", p: { id: "Record to copy: id, exact name, or list number.", newId: "New id (omit = a free one).", name: "Name of the copy." } },
  prune_unused: { en: true, d: "Find records nothing points at. collections:[\"skills\",\"items\",…] checks those collections against the whole project (records, maps, events, common events, settings); apply:true deletes them. Without collections: unused named switches/variables, items, troops and enemies. Report first, then apply.", p: { apply: "true = delete what was found (default: report only).", collections: "Database collections to check (e.g. skills, items, states, equipment, enemies, troops)." } },
  // 2단계(2026-11-16): 한꺼번에 고치기·순서·난이도·합성·게임 오버 묶음·화면 설정·스킬 트리 — 도구 글이 이미 영어다(dbBulkTools.ts).
  bulk_edit_database: { en: true, d: "Edit many database records in one call: patches (a list of {id, …fields} for one collection, merged with the same checks as its upsert tool) or op (multiply / add / set one number field on every record a filter picks, with round/min/max). The result lists changed, NOT CHANGED (why) and NOT FINISHED (how many left, next offset). Use it instead of many single upserts — e.g. «all enemy HP ×1.5» is one call." },
  reorder_database_records: { en: true, d: "Reorder a database list: a collection's records, or (recordId + field) a list inside one record. The battle menu a character sees follows its class's battleCommands (collection:'classes', field:'battleCommands'; allRecords:true = every class) — not the battleCommands collection order. order:[ids] puts those first, or move:{id, to}." },
  set_difficulties: { en: true, d: "Set the difficulty list (New Game asks when there are 2+; rows multiply enemy HP/attack, EXP, gold, encounter rate). Sends the whole list; [] removes difficulty." },
  set_monster_fusions: { en: true, d: "Set the monster fusion table (species A + species B → result). Sends the whole table." },
  set_game_over_library: { en: true, d: "Set the named game-over screens (battles/events pick one by id) and the default one. set_game_over edits only the single default screen." },
  set_play_settings: { en: true, d: "Set menuUiStyle (ESC menu design), pointerMovement (click to walk), playSurfaceScale (adaptive|integer|fit), portraitLayout (ds|fullbleed), gallery {enabled,label}. Only sent fields change." },
  upsert_skill_tree: { en: true, d: "Create, replace or delete one skill tree (growth points spent on nodes); points sets initialPoints/pointsPerLevel." },
  delete_troop_battle_page: { en: true, d: "Delete one battle-event page of a troop (troopId, pageId)." },
  upsert_database_utility: { en: true, d: "Create or replace one element (elements), terrain (terrains) or battle command (battleCommands) record by id. Battle command kind skill+skillId uses one skill directly; kind commonEvent+commonEventId runs a common event when chosen (for lines or several effects). To give a command to one actor only, use upsert_actor.battleCommandIds.", p: { "record.battleBackgroundResourceId": "Battle background id (battle-scenery-plains|forest|cave|snow|desert, or an uploaded picture id).", "record.vehiclePassage.chocobo": "Chocobo can cross this terrain.", "record.vehiclePassage.cart": "Mine cart rail.", "record.vehiclePassage.raft": "Raft water (river, shallows).", "record.commonEventId": "battleCommands kind commonEvent: the common event to run." } },
  upsert_battle_animation: { en: true, d: "Create or update a battle animation record (id, name, resourceId, scope, position, large, blendMode). Frames and timings are edited in the editor.", p: { "animation.blendMode": "add for light/fire/lightning, screen for soft light, multiply for darkness." } },
  upsert_equipment_slot: { en: true, d: "Create, rename or remove equipment slots (e.g. two relic slots). The five base slots can be renamed, not removed. Create a slot before using its id in upsert_equipment.slot or upsert_actor.initialEquipment.", p: { slots: "Slots to create or rename, in order.", "slots[].id": "Slot id (letters first; letters, digits, _ -).", "slots[].label": "Name shown in the menu.", "slots[].equipsAs": "This slot also takes equipment of that slot id (\"\" = none).", removeIds: "Slot ids to remove (refused while equipment or actors use them)." } },
  define_promotion: { en: true, d: "Define a class promotion (classId → toClassId) with level, switch, item or variable requirements; the same toClassId is replaced.", p: { classId: "Class promoted from.", toClassId: "Class promoted to." } },
  set_type_chart: { en: true, d: "Set the monster type chart: preset gen3 (17 types) or gen6 (18 types), or types[] + multipliers[attacker][defender]. multipliers with a preset overrides only those cells.", p: { preset: "gen3 | gen6. Omit to give types and multipliers yourself.", types: "Type ids, e.g. ['fire','water','grass'].", multipliers: "{ attackerType: { defenderType: multiplier } }." } },
  configure_game_systems: { en: true, d: "Switch system options on or off: battleModel, giftSystem, rewardPolicy, monsterCare, skillSystem. Only the sections you send change.", p: { battleModel: "rm2k3 = side-view RPG Maker rules (default), gen1 = monster battles.", giftSystem: "Gift system on/off.", rewardPolicy: "Battle reward rules (partial patch; all off removes it).", "rewardPolicy.participationOnly": "Only actors who fought get rewards.", "rewardPolicy.levelGapPenalty": "Exp penalty for level gaps.", "rewardPolicy.expShare": "Benched party monsters get half exp.", "rewardPolicy.expSplitAlive": "Split exp among standing participants.", "rewardPolicy.trainerPrizePerLevel": "Trainer prize = last monster level × this (0 = use rewards.gold).", monsterCare: "Walking care for party monsters (enabled:false removes it).", "monsterCare.enabled": "false removes monsterCare.", "monsterCare.stepsPerTick": "Steps per care tick (default 50).", "monsterCare.walkFriendship": "Friendship per tick (default 1).", "monsterCare.walkExp": "Exp per tick (default 1).", "monsterCare.dailyCareCap": "Daily friendship cap (default 30).", skillSystem: "Life-skill levelling on/off." } },
  define_monster_species: { en: true, d: "Create or update a capturable monster species (separate from enemies; enemy.speciesId points here). Evolutions may point only at species that exist — define the final form first. Choosing a new look: read get_monster_resource first and give appearanceTags." },
  rename_monster_species: { en: true, d: "Rename monster species and every place the old name appears (species, enemy and troop names, event lines, choices, notes, endings, common events). Ids stay. Up to 60 at once.", p: { "renames[].speciesId": "Species id.", "renames[].name": "New name." } },
  define_monster_families: { en: true, d: "Define up to 40 monster families (base form → 1-3 evolutions) at once; stats are given for the final form and scaled per stage. Each family is checked on its own; failures are in data.failed." },
  set_world_canon: { en: true, d: "Create or update the world canon: name, premise, era, tech ceiling, tone, forbidden things, world laws. Only the fields you send change." },
  upsert_world_codex: { en: true, d: "Create or replace world codex documents (people, places, factions, events, things, terms) and their relations, up to 32 at once. Resending an id replaces that whole document — send name and summary too. Hidden truths: visibility ai-hidden.", p: { "entries[].id": "Document id (resend to replace).", "entries[].type": "character | place | faction | event | item | concept | guideline.", "entries[].summary": "One or two sentences on the card.", "entries[].body": "Body text; blank lines split paragraphs.", "entries[].refs": "Game objects this document points at (maps, events, items, skills, actors).", "entries[].visibility": "ai-hidden = author-only secret.", "entries[].source": "One line of source.", relations: "a and b are document ids.", "relations[].kind": "memberOf | locatedIn | knows | enemyOf | allyOf | causedBy | owns | custom (needs note)." } },
  define_bestiary_entry: { en: true, d: "Create or replace one bestiary entry (monster name, the enemy records it covers, sections that unlock on seen / defeated / weakness / condition). Turns the bestiary on and adds it to the menu. Resending an id replaces the entry — send every section. remove:true deletes it." },
  list_bestiary: { en: true, d: "Read the bestiary: on/off, title, each entry's enemies and sections, and enemies with no entry yet." },
  upsert_schedule: { en: true, d: "Create or replace a weekly schedule (database.schedules): slots and activity cards; each activity runs a common event. planSchedule/runSchedule commands use its id. Limits: 14 slots, 40 activities.", p: { id: "Schedule id (lowercase letters, digits, _).", title: "Title on screen.", slots: "Slot chips in order (e.g. Mon-Fri).", "slots[].label": "Short chip text.", activities: "Activity cards.", "activities[].id": "Activity id (unique in this schedule).", "activities[].label": "Card title.", "activities[].description": "Card text.", "activities[].hint": "One-line hint under the card.", "activities[].commonEventId": "Common event run in that slot (must exist).", "activities[].iconItemId": "Item whose icon the card shows.", "activities[].maxUses": "Max uses in a whole playthrough.", "activities[].conditionSwitchId": "Card shows only when this switch has conditionSwitchValue.", "activities[].conditionSwitchValue": "Expected switch value (default true).", "activities[].conditionVariableId": "Card shows only when this variable comparison holds.", "activities[].conditionVariableOp": "Comparison (default >=).", "activities[].conditionVariableValue": "Comparison value (default 1)." } },
  list_schedules: { en: true, d: "List weekly schedules (id, title, slots, activities)." },
  upsert_character_profile: { en: true, d: "Create or update a character profile (display name, note, birthday, gift likes, reactions, dialogue name colour and voice). A displayName equal to a speaker name gives that speaker's lines the colour and voice." },
  delete_character_profile: { en: true, d: "Delete a character profile (project.characters). Actors and events are not deleted." },
  upsert_life_system: { en: true, d: "Set life-sim systems: daily weather table (dailyWeather) and farm animal species (farmAnimalSpecies).", p: { dailyWeather: "Daily weather table: enabled and weights per season." } },
  upsert_life_skill: { en: true, d: "Create or update a life skill record (farming, mining, foraging, fishing, combat levelling)." },
  upsert_item_upgrade: { en: true, d: "Create or update an item upgrade rule (system.itemUpgrades) by id: from item, to item, ingredients, tool capability." },
  upsert_tool_action: { en: true, d: "Create or update a tool → world action rule (system.toolActions) by id. Once one exists, the authored table replaces the default hoe/watering-can rules." },
  delete_craft_recipe: { en: true, d: "Delete one crafting recipe (system.craftRecipes) by id.", p: { id: "Recipe id." } },
  delete_fish_species: { en: true, d: "Delete one fish species (database.fishSpecies) by id; its catch rules in fishing spots go too, and empty spots are removed.", p: { id: "Fish species id." } },
  upsert_farm_building_type: { en: true, d: "Create or update a farm building type (levels, footprint, cost, graphics, allowed maps) in database.farmBuildingTypes." },
  upsert_home_decoration_type: { en: true, d: "Create or update a home decoration type (placement item, footprint, passability, orientations, graphics, allowed maps)." },
  upsert_farm_animal_building: { en: true, d: "Create or update a farm animal building (map, position, capacity, allowed species)." },
  configure_life_economy: { en: true, d: "Set life-sim economy sections: energy, shipping, bundles, worldUnlocks, makers. Only the sections you send change; a list section you send replaces that whole list." },
  configure_museum: { en: true, d: "Set the museum (system.museum): enabled, donatable items, rewards. Partial: item ids are added to the list, rewards replace by id (replaceEligibleItemIds / replaceRewards:true to replace whole lists)." },
  configure_collections: { en: true, d: "Set the collection log (system.collections): enabled, tracked items. Tracked items are added (replaceTrackedItemIds:true replaces the list)." },
  configure_seasonal_forage: { en: true, d: "Set seasonal foraging (system.seasonalForage): enabled and forage areas (map, area, daily spawns, drop table). Areas replace by id (replaceAreas:true replaces all)." },
  get_game_over: { en: true, d: "Read the game-over screen settings (system.gameOver)." },
  read_game_systems: { en: true, d: "Read battle rules, party, ESC menu rows, HUD, bestiary/map/badges and music links together, with mismatches marked." },
  get_title_screen: { en: true, d: "Read the title screen: title, background, logo, effects, intro order, transition." },
  get_project_summary: { en: true, d: "Read a project summary: title, maps (size, events), database counts, switches/variables, start, fonts, dialogue and battle window settings." },
  // ── terrain audit, repair & 1:1 flat-grid sculpting (2026-12-02) ──────────
  audit_terrain: {
    en: true,
    d: "Audit an existing map (or rect) for broken terrain: stray invisible collision overlays on flat ground, broken/unclosed cliff rims, sliced south cliffs, mismatched autotile seams, props/trees on water or cliff faces, orphan trees/bridges, 1-cell jagged water spurs, unreachable plateaus (with stair coords), uneven house foundations, and mixed legacy map.relief. Call first before repairing messy terrain.",
    p: { mapId: "Map id.", rect: "Optional {x,y,w,h} region to audit (omit for whole map)." },
  },
  repair_terrain: {
    en: true,
    d: "Deterministically repair broken terrain on an existing map (or rect) while preserving houses, door fronts, events and locked cells. Default fixes run all passes: smoothWater → healCliffs (re-bakes clean 1:1 cliffs & clears orphan fragments) → cleanStrayOverlays (removes stray invisible walls & restores missing rim collisions) → cleanConflicts (clears props/trees on water/cliffs, orphan trees & dry-land bridges) → polishAutotiles (recomputes lakeshore/sand/dirt seams & waterDepth) → connectPlateaus (places stone stairs on unreachable hills). Returns before/after audit counts.",
    p: {
      mapId: "Map id.",
      rect: "Optional {x,y,w,h} region to repair (omit for whole map).",
      fixes: "Optional subset of ['cleanStrayOverlays','smoothWater','healCliffs','cleanConflicts','polishAutotiles','connectPlateaus']. Omit for all.",
      migrateLegacyRelief: "Set true to convert legacy map.relief elevations into 1:1 flat-grid hills (locked cells stay intact).",
    },
  },
  polish_terrain: {
    en: true,
    d: "Recompute stored lower-layer autotile masks (lakeshore, sand, dirt, grass borders) in the whole map or rect to smooth square/jagged seams. Leaves non-member ground, upper props and events untouched.",
    p: { mapId: "Map id.", rect: "Optional {x,y,w,h} region (omit for whole map)." },
  },
  read_relief: {
    en: true,
    d: "Read a map's hill tier matrix (0-3 on 1:1 flat-grid, or legacy map.relief), stair count and reachability text.",
    p: { mapId: "Map id." },
  },
  sculpt_relief: {
    en: true,
    d: "Sculpt 1:1 flat-grid hills (0-3 tiers, no Y-offset lift) via ops [{op:'rect'|'plateau'|'mountain'|'ridge'|'canyon'|'terraces'|'rough'|'smooth'|'fill', ...}]. Protects locked cells and house foundations. Use reset:true only for full-map rebuild/migration.",
    p: { mapId: "Map id.", ops: "Array of relief op objects.", seed: "Random seed for rough/plateau (default 1).", reset: "true clears unlocked hills to tier 0 before applying ops." },
  },
  check_relief: {
    en: true,
    d: "Check hill reachability and return unreachable plateau rects with suggested place_terrain_ramp coordinates.",
    p: { mapId: "Map id." },
  },
  inspect_terrain: {
    en: true,
    d: "Inspect terrain mode (flat-grid vs legacy-relief), features, locked cells, house foundation flatness, doorFront coords and optional houseKits catalog. Pass includeCatalog:false when repairing existing terrain.",
    p: { mapId: "Map id.", includeCatalog: "Set false when editing/repairing existing terrain." },
  },
  design_terrain: {
    en: true,
    d: "Author or re-edit 1:1 flat-grid terrain features (contour, ridge, valley, lake, mix, mixedCluster, lock) without lifting coordinates.",
    p: { mapId: "Map id.", tool: "contour | ridge | valley | lake | mix | mixedCluster | lock.", points: "Polygon/line points [{x,y}].", editId: "Existing feature id from inspect_terrain to edit." },
  },
  lay_terrain_road: {
    en: true,
    d: "Lay a road through points [{x,y}], auto-placing stone stairs across south cliffs and wooden bridges across water on 1:1 flat-grid terrain. Stop at doorFront (not inside houses) and check reachable:true.",
    p: { mapId: "Map id.", points: "Polyline points [{x,y}].", width: "Road width 1-12 (default 3).", editId: "Existing road feature id to edit." },
  },
  place_terrain_ramp: {
    en: true,
    d: "Place a stone staircase (width 2, 4 or 6) on a 1:1 flat-grid hill cliff edge to make upper tiers walkable.",
    p: { mapId: "Map id.", at: "{x,y} on or beside the cliff edge.", width: "2 | 4 | 6 (default 2)." },
  },
  check_terrain_access: {
    en: true,
    d: "Verify real canMove walkability from a start cell to every target cell (e.g. house doorFronts) across cliffs, stairs, water and events.",
    p: { mapId: "Map id.", from: "{x,y} start cell.", targets: "Array of {x,y} destination cells." },
  },
};
