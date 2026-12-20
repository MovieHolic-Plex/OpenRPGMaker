// Builds 3 distinct simple games using OpenRPGMaker's real headless authoring tools & canonical SQLite store.
// Usage: bun scripts/qa/adversarial-game-vqa/build-simple-games.mts --out <roundDir>
import { mkdirSync, writeFileSync, rmSync } from "node:fs";
import { resolve } from "node:path";
import {
  createHeadlessBlankProject,
  prepareHeadlessTool,
  runHeadlessToolWithProject,
  serializeHeadlessProject,
  setHeadlessPublicRoot,
} from "../../../src/headless/index.ts";
import { applyUiLook } from "../../../src/project/uiLook.ts";
import { initLocalProjectStore } from "../../../electron/local-store/store.ts";
import type { Command, EventPage, GameEvent, GameMap, Project } from "../../../src/project/types.ts";

const argv = process.argv.slice(2);
const opt = (name: string, fallback?: string) => {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 ? argv[i + 1] : fallback;
};
const outRoot = resolve(opt("out", "qa-runs/adv-simple-r1")!);
mkdirSync(outRoot, { recursive: true });
setHeadlessPublicRoot(resolve("public"));

function isCellWalkable(project: Project, map: GameMap, x: number, y: number): boolean {
  if (x < 1 || y < 1 || x >= map.width - 1 || y >= map.height - 1) return false;
  const ts = project.tilesets[map.tilesetId];
  if (!ts) return true;
  const idx = y * map.width + x;
  const lower = map.lowerTiles[idx] ?? -1;
  const upper = map.upperTiles[idx] ?? -1;
  if (lower < 0) return false;
  const lp = ts.passability?.[lower];
  if (lp && !(lp.up && lp.down && lp.left && lp.right)) return false;
  if (upper >= 0) {
    const up = ts.passability?.[upper];
    if (up && !(up.up && up.down && up.left && up.right)) return false;
  }
  const extra = (map as { extraLayers?: Record<string, number[]> }).extraLayers;
  if (extra) {
    for (const arr of Object.values(extra)) {
      const t = arr?.[idx] ?? -1;
      if (t >= 0) {
        const ep = ts.passability?.[t];
        if (ep && !(ep.up && ep.down && ep.left && ep.right)) return false;
      }
    }
  }
  return true;
}

/** Find the largest connected walkable cluster and return well-spaced coordinates inside it. */
function findWalkableClusterSpots(project: Project, map: GameMap, count: number): { x: number; y: number }[] {
  const visited = new Uint8Array(map.width * map.height);
  let bestCluster: { x: number; y: number }[] = [];
  const occupied = new Set((map.events ?? []).map((e) => `${e.x},${e.y}`));

  for (let y = 2; y < map.height - 2; y++) {
    for (let x = 2; x < map.width - 2; x++) {
      const k = y * map.width + x;
      if (visited[k] || !isCellWalkable(project, map, x, y)) continue;
      const q: { x: number; y: number }[] = [{ x, y }];
      visited[k] = 1;
      const comp: { x: number; y: number }[] = [];
      for (let head = 0; head < q.length; head++) {
        const cur = q[head]!;
        comp.push(cur);
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const nx = cur.x + dx;
          const ny = cur.y + dy;
          if (nx < 1 || ny < 1 || nx >= map.width - 1 || ny >= map.height - 1) continue;
          const nk = ny * map.width + nx;
          if (visited[nk] || !isCellWalkable(project, map, nx, ny)) continue;
          visited[nk] = 1;
          q.push({ x: nx, y: ny });
        }
      }
      if (comp.length > bestCluster.length) bestCluster = comp;
    }
  }

  // Prefer cells near the cluster centroid that are free and have open neighbors
  const free = bestCluster.filter((c) => !occupied.has(`${c.x},${c.y}`));
  if (free.length === 0) {
    return Array.from({ length: count }, (_, i) => ({ x: Math.min(map.width - 2, 4 + i * 2), y: Math.min(map.height - 2, 4) }));
  }
  const cx = free.reduce((s, c) => s + c.x, 0) / free.length;
  const cy = free.reduce((s, c) => s + c.y, 0) / free.length;
  free.sort((a, b) => Math.hypot(a.x - cx, a.y - cy) - Math.hypot(b.x - cx, b.y - cy));

  const picked: { x: number; y: number }[] = [];
  for (const cand of free) {
    // Keep at least 2 tiles spacing so characters/events don't crowd or block each other
    if (picked.every((p) => Math.abs(p.x - cand.x) + Math.abs(p.y - cand.y) >= 3)) {
      picked.push(cand);
      if (picked.length >= count) break;
    }
  }
  while (picked.length < count) {
    const fallback = free.find((c) => picked.every((p) => p.x !== c.x || p.y !== c.y)) ?? free[0]!;
    picked.push(fallback);
  }
  return picked;
}

function makeEvent(
  id: string,
  name: string,
  x: number,
  y: number,
  pages: EventPage[],
): GameEvent {
  return {
    id,
    name,
    x,
    y,
    trigger: pages[0]?.trigger ?? { kind: "action" },
    commands: pages[0]?.commands ?? [],
    pages,
  } as GameEvent;
}

function charPage(
  id: string,
  name: string,
  sprite: string,
  charIndex: number,
  commands: Command[],
  options: { conditions?: EventPage["conditions"]; trigger?: EventPage["trigger"]; priority?: EventPage["priority"] } = {},
): EventPage {
  return {
    id,
    name,
    conditions: options.conditions ?? [],
    graphic: {
      sprite: { type: "bundled", id: sprite },
      characterIndex: charIndex,
      direction: "down",
      pattern: 1,
      transparent: false,
    },
    animationType: "step",
    trigger: options.trigger ?? { kind: "action" },
    priority: options.priority ?? "same",
    movement: { type: "fixed", speed: 3, frequency: 3 },
    commands,
  } as unknown as EventPage;
}

function objectPage(
  id: string,
  name: string,
  sprite: string,
  charIndex: number,
  commands: Command[],
  options: { conditions?: EventPage["conditions"]; trigger?: EventPage["trigger"]; priority?: EventPage["priority"]; transparent?: boolean } = {},
): EventPage {
  return {
    id,
    name,
    conditions: options.conditions ?? [],
    graphic: {
      sprite: { type: "bundled", id: sprite },
      characterIndex: charIndex,
      direction: "down",
      pattern: 1,
      transparent: options.transparent ?? false,
    },
    animationType: "fixedGraphic",
    trigger: options.trigger ?? { kind: "action" },
    priority: options.priority ?? "same",
    movement: { type: "fixed", speed: 3, frequency: 3 },
    commands,
  } as unknown as EventPage;
}

async function runTool(project: Project, name: string, args: Record<string, unknown>): Promise<{ project: Project; data: unknown }> {
  await prepareHeadlessTool(name, args, project);
  const res = runHeadlessToolWithProject(project, name, args);
  if (!res.result.ok) {
    throw new Error(`Tool ${name} failed: ${res.result.summary} :: ${JSON.stringify(res.result.issues ?? [])}`);
  }
  return { project: res.project, data: res.result.data };
}

function setSimpleOpening(project: Project, title: string, lines: readonly [string, string]): void {
  project.system.opening = {
    enabled: true,
    skippable: true,
    scenes: [
      { id: "open_1", kind: "text", durationMs: 2600, narration: lines[0] },
      { id: "open_2", kind: "text", durationMs: 2400, narration: `${lines[1]}\n\n— ${title} —` },
    ],
  } as Project["system"]["opening"];
}

async function persistGame(gameId: string, project: Project): Promise<{ gameId: string; projectDir: string; livePath: string; title: string; maps: number }> {
  const gameDir = resolve(outRoot, gameId);
  const projectDir = resolve(gameDir, "project");
  rmSync(gameDir, { recursive: true, force: true });
  mkdirSync(projectDir, { recursive: true });

  const localStore = await initLocalProjectStore({ projectDir, projectId: `adv-${gameId}` });
  try {
    const saved = await localStore.saveProject(project);
    if (saved.kind !== "saved") throw new Error(`SQLite save conflict for ${gameId}`);
  } finally {
    localStore.close();
  }

  const livePath = resolve(gameDir, "live.json");
  writeFileSync(livePath, serializeHeadlessProject(project));
  writeFileSync(resolve(gameDir, "project.json"), serializeHeadlessProject(project));
  return {
    gameId,
    projectDir,
    livePath,
    title: project.meta.title,
    maps: Object.keys(project.maps).length,
  };
}

// ── Game 1: Classic Fantasy Snow JRPG ───────────────────────────────────────────
async function buildSnowJrpg(): Promise<Project> {
  let project = createHeadlessBlankProject();
  const title = "서리빛 마을과 얼음 동굴";
  project.meta.title = title;
  project.meta.author = "OPRN Adversarial QA";

  const m1 = await runTool(project, "create_map", { name: "서리빛 마을", id: "map_snow_village", themeScene: "snow_north:village", seed: 101 });
  project = m1.project;
  const m2 = await runTool(project, "create_map", { name: "얼음 동굴", id: "map_ice_cave", themeScene: "snow_north:cave", seed: 102 });
  project = m2.project;

  // Remove initial empty starter map if present
  if (project.maps["map_blank_start"]) {
    delete project.maps["map_blank_start"];
  }
  project.startMapId = "map_snow_village";
  project.mapTree = {
    mapId: "map_snow_village",
    children: [{ mapId: "map_ice_cave", children: [] }],
  };

  // Apply distinctive UI Look ("kingdom") + custom title
  applyUiLook(project, "kingdom", { force: true });
  project.system.titleScreen = {
    ...(project.system.titleScreen ?? {}),
    title,
    subtitle: "북방 설원의 얼어붙은 봉인을 깨워라",
    backgroundResourceId: "map-view:map_snow_village",
    logoStyle: "metal",
    menuStyle: "window",
  };
  setSimpleOpening(project, title, [
    "만년설이 덮인 북방 서리빛 마을에 밤마다 냉기가 스며들고 있다.",
    "얼음 동굴 깊은 곳의 수호자를 쓰러뜨려 마을의 난로를 되살려라.",
  ]);

  // Configure Hero, Item, Enemy, Troop, Ending
  const hero = project.database.actors[0]!;
  hero.name = "아린";
  hero.title = "설원 순찰대원";
  hero.characterResourceId = "easyrpg-charset-actor1";
  hero.characterIndex = 0;

  const firstItem = project.database.items[0]!;
  const enemy = project.database.enemies[0]!;
  enemy.name = "서리 결정 슬라임";
  enemy.maxHp = 48;
  enemy.attack = 10;
  enemy.defense = 4;
  enemy.exp = 35;
  enemy.gold = 60;

  const troop = project.database.troops[0]!;
  troop.name = "얼음 동굴의 서리 수호자";
  troop.previewBackgroundResourceId = "battle-scenery-snow";
  troop.members = [{ enemyId: enemy.id, x: 160, y: 120 }];

  project.switches[0]!.name = "촌장 의뢰 수락";
  project.switches[1]!.name = "얼음 수호자 격파";
  project.endings = [
    {
      id: "end_snow_clear",
      name: "되살아난 서리빛 마을",
      conditions: [],
      priority: 1,
      presentation: { backgroundResourceId: "map-view:map_snow_village" },
      epilogue: [{ kind: "text", body: "얼음 동굴의 냉기가 가시고 서리빛 마을에 따뜻한 봄빛이 돌아왔다." }],
    },
  ];

  // Place walkable spots in Map 1 & Map 2
  const map1 = project.maps["map_snow_village"]!;
  const map2 = project.maps["map_ice_cave"]!;
  const s1 = findWalkableClusterSpots(project, map1, 5);
  const s2 = findWalkableClusterSpots(project, map2, 4);

  project.startPos = { x: s1[0]!.x, y: s1[0]!.y };
  map1.events = [
    makeEvent("ev_snow_elder", "마을 촌장", s1[1]!.x, s1[1]!.y, [
      charPage("ev_snow_elder_p1", "의뢰 전", "tex_easyrpg_charset_people1", 0, [
        { kind: "text", speaker: "촌장 하르만", body: "아린, 북쪽 얼음 동굴에서 서리 수호자가 깨어났네. 마을이 얼어붙기 전에 막아 주겠나?" },
        {
          kind: "choices",
          prompt: "촌장의 의뢰를 수락할까?",
          options: [
            {
              text: "지금 바로 얼음 동굴로 향하겠습니다",
              branch: [
                { kind: "setSwitch", switchId: "sw_0001", value: true },
                { kind: "changeGold", op: "+=", amount: 50 },
                { kind: "text", speaker: "촌장 하르만", body: "고맙네! 노잣돈 50G를 챙겨 두게. 동쪽 표지판 너머가 동굴 입구일세." },
              ],
            },
            {
              text: "장비를 먼저 둘러보겠습니다",
              branch: [
                { kind: "text", speaker: "촌장 하르만", body: "옆의 보급 상인에게 들러 포션을 준비해 두게나." },
              ],
            },
          ],
        } as Command,
      ]),
      charPage(
        "ev_snow_elder_p2",
        "의뢰 수락 후",
        "tex_easyrpg_charset_people1",
        0,
        [{ kind: "text", speaker: "촌장 하르만", body: "얼음 동굴의 서리 수호자를 쓰러뜨리면 마을에 봄이 돌아올 걸세!" }],
        { conditions: [{ kind: "switch", switchId: "sw_0001", value: true }] },
      ),
    ]),
    makeEvent("ev_snow_merchant", "설원 보급 상인", s1[2]!.x, s1[2]!.y, [
      charPage("ev_snow_merchant_p1", "상점", "tex_easyrpg_charset_people1", 3, [
        { kind: "text", speaker: "보급 상인", body: "추운 동굴에 들어가기 전에 회복약을 챙겨 가세요!" },
        { kind: "shop", shopType: "normal", title: "서리빛 보급소", itemIds: [firstItem.id], allowSell: true } as Command,
      ]),
    ]),
    makeEvent("ev_snow_hearth", "치유의 모닥불", s1[3]!.x, s1[3]!.y, [
      objectPage("ev_snow_hearth_p1", "회복", "tex_easyrpg_charset_object1", 0, [
        { kind: "recoverAll" },
        { kind: "text", body: "따뜻한 모닥불 곁에서 체력과 기력을 모두 회복했다." },
      ]),
    ]),
    makeEvent("ev_snow_to_cave", "얼음 동굴 입구", s1[4]!.x, s1[4]!.y, [
      objectPage("ev_snow_to_cave_p1", "이동", "tex_easyrpg_charset_object1", 2, [
        { kind: "text", body: "차가운 바람이 불어오는 얼음 동굴 안으로 들어간다." },
        { kind: "transfer", mapId: "map_ice_cave", x: s2[0]!.x, y: s2[0]!.y, direction: "up", fade: "black" },
      ]),
    ]),
  ];

  map2.events = [
    makeEvent("ev_cave_return", "마을로 돌아가는 길", s2[1]!.x, s2[1]!.y, [
      objectPage("ev_cave_return_p1", "귀환", "tex_easyrpg_charset_object1", 2, [
        { kind: "transfer", mapId: "map_snow_village", x: s1[0]!.x, y: s1[0]!.y, direction: "down", fade: "black" },
      ]),
    ]),
    makeEvent("ev_cave_chest", "서리 보물상자", s2[2]!.x, s2[2]!.y, [
      objectPage("ev_cave_chest_p1", "닫힘", "tex_easyrpg_charset_object1", 1, [
        { kind: "changeGold", op: "+=", amount: 120 },
        { kind: "setSelfSwitch", key: "A", value: true },
        { kind: "text", body: "상자 안에서 반짝이는 은화 120G를 손에 넣었다!" },
      ]),
      objectPage(
        "ev_cave_chest_p2",
        "열림",
        "tex_easyrpg_charset_object1",
        1,
        [{ kind: "text", body: "이미 비어 있는 상자다." }],
        { conditions: [{ kind: "selfSwitch", key: "A", value: true }] },
      ),
    ]),
    makeEvent("ev_cave_boss", "얼음 수호자", s2[3]!.x, s2[3]!.y, [
      charPage("ev_cave_boss_p1", "전투", "tex_easyrpg_charset_monster1", 0, [
        { kind: "text", speaker: "서리 결정 슬라임", body: "키이익—! 동굴의 영원한 겨울을 방해하는 자는 얼려 주마!" },
        {
          kind: "battleProcessing",
          troopId: troop.id,
          canEscape: true,
          canLose: false,
          branchOnResult: true,
          victoryBranch: [
            { kind: "setSwitch", switchId: "sw_0002", value: true },
            { kind: "text", speaker: "아린", body: "해냈다! 얼음 동굴의 차가운 핵이 산산이 부서졌어!" },
            { kind: "triggerEnding", endingId: "end_snow_clear" },
          ],
          escapeBranch: [
            { kind: "text", body: "일단 한 발 물러섰다. 준비를 마치고 다시 도전하자." },
          ],
        } as Command,
      ]),
    ]),
  ];

  return project;
}

// ── Game 2: Gothic Manor Mystery / Puzzle Adventure ─────────────────────────────
async function buildGothicMystery(): Promise<Project> {
  let project = createHeadlessBlankProject();
  const title = "황혼 저택의 암호";
  project.meta.title = title;
  project.meta.author = "OPRN Adversarial QA";

  const m1 = await runTool(project, "create_map", { name: "황혼 저택 정원", id: "map_gothic_grounds", themeScene: "gothic:manor-grounds", seed: 201 });
  project = m1.project;
  const m2 = await runTool(project, "create_map", { name: "저택 서재", id: "map_gothic_library", themeScene: "gothic:library", seed: 202 });
  project = m2.project;

  if (project.maps["map_blank_start"]) delete project.maps["map_blank_start"];
  project.startMapId = "map_gothic_grounds";
  project.mapTree = {
    mapId: "map_gothic_grounds",
    children: [{ mapId: "map_gothic_library", children: [] }],
  };

  applyUiLook(project, "haunted", { force: true });
  project.system.titleScreen = {
    ...(project.system.titleScreen ?? {}),
    title,
    subtitle: "자정의 시계가 멈춘 저택에서 진실을 찾아라",
    backgroundResourceId: "map-view:map_gothic_grounds",
    logoStyle: "stone",
    menuStyle: "plain",
  };
  setSimpleOpening(project, title, [
    "안개가 짙게 깔린 황혼 저택에서 가문의 은시계가 감쪽같이 사라졌다.",
    "정원의 단서를 모아 잠긴 서재 문을 열고 진짜 암호를 밝혀내야 한다.",
  ]);

  const hero = project.database.actors[0]!;
  hero.name = "세라";
  hero.title = "사설 탐정";
  hero.characterResourceId = "easyrpg-charset-actor2";
  hero.characterIndex = 1;
  delete hero.battleCharacterResourceId;

  project.switches[0]!.name = "정원 단서 발견";
  project.switches[1]!.name = "서재 암호 해독";
  project.variables[0]!.name = "수집 단서 수";

  project.endings = [
    {
      id: "end_gothic_truth",
      name: "자정의 진실",
      conditions: [],
      priority: 1,
      presentation: { backgroundResourceId: "map-view:map_gothic_library" },
      epilogue: [{ kind: "text", body: "초상화 뒤 숨겨진 금고에서 가문의 은시계를 되찾았다." }],
    },
  ];

  const map1 = project.maps["map_gothic_grounds"]!;
  const map2 = project.maps["map_gothic_library"]!;
  const s1 = findWalkableClusterSpots(project, map1, 5);
  const s2 = findWalkableClusterSpots(project, map2, 4);

  project.startPos = { x: s1[0]!.x, y: s1[0]!.y };
  map1.events = [
    makeEvent("ev_gothic_butler", "저택 집사", s1[1]!.x, s1[1]!.y, [
      charPage("ev_gothic_butler_p1", "안내", "tex_easyrpg_charset_people2", 0, [
        { kind: "text", speaker: "집사 에드워드", body: "탐정님, 서재 문은 정원 어딘가의 열쇠 메모를 찾으셔야 열 수 있습니다." },
        {
          kind: "choices",
          prompt: "집사에게 무엇을 물어볼까?",
          options: [
            {
              text: "마지막으로 서재에 들어간 사람은 누구죠?",
              branch: [
                { kind: "text", speaker: "집사 에드워드", body: "자정 직전, 촛불이 꺼질 때쯤 시계 종소리가 세 번 울렸습니다." },
              ],
            },
            {
              text: "정원부터 조사해 보겠습니다",
              branch: [
                { kind: "text", speaker: "집사 에드워드", body: "등불 옆 찢어진 일기장을 꼭 확인해 보십시오." },
              ],
            },
          ],
        } as Command,
      ]),
    ]),
    makeEvent("ev_gothic_clue1", "찢어진 일기장", s1[2]!.x, s1[2]!.y, [
      objectPage("ev_gothic_clue1_p1", "단서", "tex_easyrpg_charset_object1", 3, [
        { kind: "setSwitch", switchId: "sw_0001", value: true },
        { kind: "setVariable", variableId: "var_0001", op: "+=", value: 1 },
        { kind: "text", body: "일기장 메모를 발견했다: 『서재 초상화의 암호는 자정의 종소리 — III(셋)』. 서재 열쇠도 함께 얻었다!" },
      ]),
    ]),
    makeEvent("ev_gothic_clue2", "꺼진 등불", s1[3]!.x, s1[3]!.y, [
      objectPage("ev_gothic_clue2_p1", "등불", "tex_easyrpg_charset_object1", 0, [
        { kind: "setVariable", variableId: "var_0001", op: "+=", value: 1 },
        { kind: "text", body: "아직 미지근한 등불이다. 누군가 서재로 급히 들어간 흔적이 남아 있다." },
      ]),
    ]),
    makeEvent("ev_gothic_door", "저택 서재 문", s1[4]!.x, s1[4]!.y, [
      objectPage("ev_gothic_door_locked", "잠김", "tex_easyrpg_charset_object1", 2, [
        { kind: "text", body: "굳게 잠겨 있다. 정원의 일기장에서 서재 열쇠를 찾아야 한다." },
      ]),
      objectPage(
        "ev_gothic_door_open",
        "열림",
        "tex_easyrpg_charset_object1",
        2,
        [
          { kind: "text", body: "열쇠로 서재 문을 열고 촛불이 흔들리는 실내로 들어섰다." },
          { kind: "transfer", mapId: "map_gothic_library", x: s2[0]!.x, y: s2[0]!.y, direction: "up", fade: "black" },
        ],
        { conditions: [{ kind: "switch", switchId: "sw_0001", value: true }] },
      ),
    ]),
  ];

  map2.events = [
    makeEvent("ev_lib_return", "정원으로 나가는 문", s2[1]!.x, s2[1]!.y, [
      objectPage("ev_lib_return_p1", "출구", "tex_easyrpg_charset_object1", 2, [
        { kind: "transfer", mapId: "map_gothic_grounds", x: s1[0]!.x, y: s1[0]!.y, direction: "down", fade: "black" },
      ]),
    ]),
    makeEvent("ev_lib_scholar", "서재 기록관", s2[2]!.x, s2[2]!.y, [
      charPage("ev_lib_scholar_p1", "대화", "tex_easyrpg_charset_people2", 2, [
        { kind: "text", speaker: "기록관 로렌", body: "벽면의 초상화 금고에 정확한 숫자를 맞추면 은시계가 드러날 거예요." },
      ]),
    ]),
    makeEvent("ev_lib_portrait", "수수께끼 초상화 금고", s2[3]!.x, s2[3]!.y, [
      objectPage("ev_lib_portrait_p1", "퍼즐", "tex_easyrpg_charset_object1", 1, [
        { kind: "text", body: "초상화 아래 다이얼에 『자정의 종소리 횟수』를 입력해야 한다." },
        {
          kind: "choices",
          prompt: "어느 숫자로 다이얼을 맞출까?",
          options: [
            {
              text: "III — 종소리 세 번",
              branch: [
                { kind: "setSwitch", switchId: "sw_0002", value: true },
                { kind: "text", speaker: "세라", body: "찰칵! 금고가 열리며 사라진 가문의 은시계가 나타났다!" },
                { kind: "triggerEnding", endingId: "end_gothic_truth" },
              ],
            },
            {
              text: "XII — 열두 시 정각",
              branch: [
                { kind: "text", body: "둔탁한 소리와 함께 잠금장치가 움직이지 않는다. 집사의 증언을 다시 떠올려 보자." },
              ],
            },
          ],
        } as Command,
      ]),
    ]),
  ];

  return project;
}

// ── Game 3: Pirate Isles Deck & Ghost Reef Adventure ────────────────────────────
async function buildPirateAdventure(): Promise<Project> {
  let project = createHeadlessBlankProject();
  const title = "황금 갑판과 유령 암초";
  project.meta.title = title;
  project.meta.author = "OPRN Adversarial QA";

  const m1 = await runTool(project, "create_map", { name: "황금 해적선 갑판", id: "map_pirate_deck", themeScene: "pirate_isles:deck", seed: 301 });
  project = m1.project;
  const m2 = await runTool(project, "create_map", { name: "유령 암초 난파선", id: "map_pirate_wreck", themeScene: "pirate_isles:wreck", seed: 302 });
  project = m2.project;

  if (project.maps["map_blank_start"]) delete project.maps["map_blank_start"];
  project.startMapId = "map_pirate_deck";
  project.mapTree = {
    mapId: "map_pirate_deck",
    children: [{ mapId: "map_pirate_wreck", children: [] }],
  };

  applyUiLook(project, "storybook", { force: true });
  project.system.titleScreen = {
    ...(project.system.titleScreen ?? {}),
    title,
    subtitle: "검은 돛을 올리고 저주받은 보물 암초로 출항하라",
    backgroundResourceId: "map-view:map_pirate_deck",
    logoStyle: "gold",
    menuStyle: "plain",
  };
  setSimpleOpening(project, title, [
    "붉은 노을 아래 출항한 황금 해적선 앞에 안개 낀 유령 암초가 모습을 드러냈다.",
    "갑판에서 보급을 마치고 난파선 선장을 꺾어 전설의 나침반을 손에 넣어라.",
  ]);

  const hero = project.database.actors[0]!;
  hero.name = "마르코";
  hero.title = "항해사";
  hero.characterResourceId = "easyrpg-charset-actor3";
  hero.characterIndex = 2;
  delete hero.battleCharacterResourceId;

  const firstItem = project.database.items[0]!;
  const enemy = project.database.enemies[0]!;
  enemy.name = "유령 난파선 선장";
  enemy.maxHp = 52;
  enemy.attack = 11;
  enemy.defense = 4;
  enemy.exp = 45;
  enemy.gold = 90;

  const troop = project.database.troops[0]!;
  troop.name = "암초의 유령 선장";
  troop.previewBackgroundResourceId = "battle-scenery-desert";
  (troop as { backdropLayers?: unknown[] }).backdropLayers = [{ preset: "night", opacity: 55, blendMode: "multiply" }];
  troop.members = [{ enemyId: enemy.id, x: 160, y: 120 }];

  project.switches[0]!.name = "유령 선장 격파";
  project.endings = [
    {
      id: "end_pirate_compass",
      name: "황금 나침반의 주인",
      conditions: [],
      priority: 1,
      presentation: { backgroundResourceId: "map-view:map_pirate_deck" },
      epilogue: [{ kind: "text", body: "유령 암초의 저주를 풀고 새로운 바다로 돛을 올렸다." }],
    },
  ];

  const map1 = project.maps["map_pirate_deck"]!;
  const map2 = project.maps["map_pirate_wreck"]!;
  const s1 = findWalkableClusterSpots(project, map1, 4);
  const s2 = findWalkableClusterSpots(project, map2, 4);

  project.startPos = { x: s1[0]!.x, y: s1[0]!.y };
  map1.events = [
    makeEvent("ev_pirate_captain", "선장 바르보사", s1[1]!.x, s1[1]!.y, [
      charPage("ev_pirate_captain_p1", "선장", "tex_easyrpg_charset_people3", 0, [
        { kind: "text", speaker: "선장 바르보사", body: "마르코! 전방 유령 암초에 전설의 황금 나침반이 잠들어 있다. 상륙할 준비는 됐나?" },
        {
          kind: "choices",
          prompt: "선장에게 대답하자",
          options: [
            {
              text: "언제든 상륙하겠습니다!",
              branch: [{ kind: "text", speaker: "선장 바르보사", body: "좋아, 보트를 내렸다! 암초의 유령 선장을 조심하게." }],
            },
            {
              text: "보급품부터 챙기겠습니다",
              branch: [{ kind: "text", speaker: "선장 바르보사", body: "갑판 보급 담당에게 들러 물약을 챙겨 두게." }],
            },
          ],
        } as Command,
      ]),
    ]),
    makeEvent("ev_pirate_qm", "갑판 보급 담당", s1[2]!.x, s1[2]!.y, [
      charPage("ev_pirate_qm_p1", "상점", "tex_easyrpg_charset_people3", 2, [
        { kind: "text", speaker: "보급 담당", body: "바다 괴물과 싸우려면 회복 물약은 필수지!" },
        { kind: "shop", shopType: "normal", title: "갑판 보급 창고", itemIds: [firstItem.id], allowSell: true } as Command,
      ]),
    ]),
    makeEvent("ev_pirate_boat", "암초행 상륙 보트", s1[3]!.x, s1[3]!.y, [
      objectPage("ev_pirate_boat_p1", "상륙", "tex_easyrpg_charset_object1", 2, [
        { kind: "text", body: "보트를 저어 유령 암초 난파선으로 상륙한다!" },
        { kind: "transfer", mapId: "map_pirate_wreck", x: s2[0]!.x, y: s2[0]!.y, direction: "up", fade: "black" },
      ]),
    ]),
  ];

  map2.events = [
    makeEvent("ev_wreck_return", "해적선 복귀 보트", s2[1]!.x, s2[1]!.y, [
      objectPage("ev_wreck_return_p1", "복귀", "tex_easyrpg_charset_object1", 2, [
        { kind: "transfer", mapId: "map_pirate_deck", x: s1[0]!.x, y: s1[0]!.y, direction: "down", fade: "black" },
      ]),
    ]),
    makeEvent("ev_wreck_chest", "난파선 보물상자", s2[2]!.x, s2[2]!.y, [
      objectPage("ev_wreck_chest_p1", "보물", "tex_easyrpg_charset_object1", 1, [
        { kind: "changeGold", op: "+=", amount: 200 },
        { kind: "setSelfSwitch", key: "A", value: true },
        { kind: "text", body: "낡은 보물상자에서 금화 200G를 발견했다!" },
      ]),
      objectPage(
        "ev_wreck_chest_p2",
        "열림",
        "tex_easyrpg_charset_object1",
        1,
        [{ kind: "text", body: "이미 비어 있다." }],
        { conditions: [{ kind: "selfSwitch", key: "A", value: true }] },
      ),
    ]),
    makeEvent("ev_wreck_boss", "유령 선장", s2[3]!.x, s2[3]!.y, [
      charPage("ev_wreck_boss_p1", "결투", "tex_easyrpg_charset_monster1", 2, [
        { kind: "text", speaker: "유령 난파선 선장", body: "크하하하! 황금 나침반을 노리는 애송이냐? 내 칼을 받아라!" },
        {
          kind: "battleProcessing",
          troopId: troop.id,
          canEscape: true,
          canLose: false,
          branchOnResult: true,
          victoryBranch: [
            { kind: "setSwitch", switchId: "sw_0001", value: true },
            { kind: "text", speaker: "마르코", body: "유령 선장이 안개 속으로 사라지며 황금 나침반을 남겼다!" },
            { kind: "triggerEnding", endingId: "end_pirate_compass" },
          ],
        } as Command,
      ]),
    ]),
  ];

  return project;
}

const results = [];
results.push(await persistGame("01-snow-jrpg", await buildSnowJrpg()));
results.push(await persistGame("02-gothic-mystery", await buildGothicMystery()));
results.push(await persistGame("03-pirate-adventure", await buildPirateAdventure()));

writeFileSync(resolve(outRoot, "games-manifest.json"), JSON.stringify({ outRoot, games: results }, null, 2));
console.log(JSON.stringify({ ok: true, outRoot, games: results }, null, 2));
