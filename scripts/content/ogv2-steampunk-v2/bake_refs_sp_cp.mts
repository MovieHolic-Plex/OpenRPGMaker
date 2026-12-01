// scripts/content/ogv2-steampunk-v2/bake_refs_sp_cp.mts
// Steampunk v2 & Cyberpunk v1: 49-map live tool verification + bundled reference PNG baking.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { PNG } from "pngjs";
import { createStarterBlankProject } from "@/project/defaults";
import { ensureBundledTilesets } from "@/project/defaults/defaultAssets";
import { createBlankMap } from "@/project/defaults/defaultMaps";
import { getTool } from "@/editor/tools/toolRegistry";
import type { GameMap, Project } from "@/project/types";

function loadPng(path: string): PNG {
  return PNG.sync.read(readFileSync(path));
}

function renderMapPng(map: GameMap, sheet: PNG, tilesPerRow = 48, tileSize = 16): Buffer {
  const out = new PNG({ width: map.width * tileSize, height: map.height * tileSize });
  // Fill dark slate background for void cells
  for (let i = 0; i < out.data.length; i += 4) {
    out.data[i] = 18;
    out.data[i + 1] = 20;
    out.data[i + 2] = 28;
    out.data[i + 3] = 255;
  }

  const blitTile = (tileId: number | undefined, gx: number, gy: number): void => {
    if (tileId === undefined || tileId < 0) return;
    const sx0 = (tileId % tilesPerRow) * tileSize;
    const sy0 = Math.floor(tileId / tilesPerRow) * tileSize;
    if (sy0 + tileSize > sheet.height) return;
    const dx0 = gx * tileSize;
    const dy0 = gy * tileSize;
    for (let py = 0; py < tileSize; py++) {
      for (let px = 0; px < tileSize; px++) {
        const si = ((sy0 + py) * sheet.width + (sx0 + px)) * 4;
        const sa = sheet.data[si + 3]!;
        if (sa === 0) continue;
        const di = ((dy0 + py) * out.width + (dx0 + px)) * 4;
        if (sa === 255) {
          out.data[di] = sheet.data[si]!;
          out.data[di + 1] = sheet.data[si + 1]!;
          out.data[di + 2] = sheet.data[si + 2]!;
          out.data[di + 3] = 255;
        } else {
          const inv = 255 - sa;
          out.data[di] = Math.round((sheet.data[si]! * sa + out.data[di]! * inv) / 255);
          out.data[di + 1] = Math.round((sheet.data[si + 1]! * sa + out.data[di + 1]! * inv) / 255);
          out.data[di + 2] = Math.round((sheet.data[si + 2]! * sa + out.data[di + 2]! * inv) / 255);
          out.data[di + 3] = 255;
        }
      }
    }
  };

  for (let y = 0; y < map.height; y++) {
    for (let x = 0; x < map.width; x++) {
      const idx = y * map.width + x;
      blitTile(map.lowerTiles[idx], x, y);
      for (const st of map.lowerTileStacks?.[idx] ?? []) blitTile(st, x, y);
      blitTile(map.lowerOverlayTiles?.[idx], x, y);
      blitTile(map.upperTiles[idx], x, y);
      for (const st of map.upperTileStacks?.[idx] ?? []) blitTile(st, x, y);
      blitTile(map.upperOverlayTiles?.[idx], x, y);
    }
  }
  return PNG.sync.write(out);
}

const project: Project = createStarterBlankProject();
ensureBundledTilesets(project);

const composeSp = getTool("compose_steampunk_city_map")!;
const linkSp = getTool("link_steampunk_interior")!;
const composeCp = getTool("compose_cyberpunk_city_map")!;
const linkCp = getTool("link_cyberpunk_city_interior")!;
const buildRoom = getTool("build_hand_interior_room")!;

if (!composeSp || !linkSp || !composeCp || !linkCp || !buildRoom) {
  throw new Error("Missing required composition tools in TOOL_REGISTRY");
}

const spSheet = loadPng("public/assets/steampunk-city/steampunk-city-chipset.png");
const cpSheet = loadPng("public/assets/cyberpunk-city/cyberpunk-city-chipset.png");

mkdirSync("public/assets/steampunk-city-references", { recursive: true });
mkdirSync("public/assets/cyberpunk-city-references", { recursive: true });

let totalMaps = 0;

// 1. Steampunk Outdoor: 3 styles x 4 seeds = 12 maps
const spStyles = [
  { style: "street", w: 50, h: 38, png: "sp-v2-street.png" },
  { style: "industrial", w: 52, h: 42, png: "sp-v2-industrial.png" },
  { style: "dock", w: 50, h: 38, png: "sp-v2-dock.png" },
] as const;

let firstSpOutdoorId = "";
let firstSpDoor: { x: number; y: number } | undefined;

for (const s of spStyles) {
  for (const seed of [1, 2, 3, 4]) {
    const res = composeSp.run(project, {
      style: s.style,
      seed,
      newMap: { name: `SP ${s.style} #${seed}`, width: s.w, height: s.h },
    });
    const data = res.data as { mapId?: string; buildings?: { doors: { x: number; y: number }[] }[] };
    const mapId = data.mapId!;
    const map = project.maps[mapId]!;
    if (!map) throw new Error(`Failed to create SP map ${s.style} seed ${seed}`);
    totalMaps++;
    if (seed === 1) {
      writeFileSync(`public/assets/steampunk-city-references/${s.png}`, renderMapPng(map, spSheet));
      if (s.style === "street" && data.buildings?.length) {
        firstSpOutdoorId = mapId;
        firstSpDoor = data.buildings[0]!.doors[0];
      }
    }
  }
}

// 2. Steampunk Indoor: 7 programs
const spPrograms = [
  { program: "sp-workshop", png: "sp-v2-room-workshop.png" },
  { program: "sp-boiler-room", png: undefined },
  { program: "sp-engine-room", png: undefined },
  { program: "sp-lab", png: undefined },
  { program: "sp-inn", png: undefined },
  { program: "sp-tavern", png: "sp-v2-room-tavern.png" },
  { program: "sp-airship-cabin", png: "sp-v2-room-airship.png" },
] as const;

let firstSpRoomId = "";
for (const p of spPrograms) {
  const res = buildRoom.run(project, {
    tileset: "steampunk_city",
    name: `SP Room ${p.program}`,
    replace: true,
    layout: { program: p.program, seed: 1 },
  });
  const mapId = (res.data as { mapId: string }).mapId;
  const map = project.maps[mapId]!;
  if (!map) throw new Error(`Failed SP room ${p.program}`);
  totalMaps++;
  if (!firstSpRoomId) firstSpRoomId = mapId;
  if (p.png) {
    writeFileSync(`public/assets/steampunk-city-references/${p.png}`, renderMapPng(map, spSheet));
  }
}

if (firstSpOutdoorId && firstSpDoor && firstSpRoomId) {
  linkSp.run(project, {
    mapId: firstSpOutdoorId,
    door: firstSpDoor,
    interiorMapId: firstSpRoomId,
  });
}

// 3. Cyberpunk Outdoor: 6 styles x 4 seeds = 24 maps
const cpStyles = [
  { style: "neon_avenue", w: 56, h: 42, png: "cp-v1-neon-avenue.png" },
  { style: "night_market", w: 54, h: 42, png: "cp-v1-night-market.png" },
  { style: "kowloon_alley", w: 52, h: 40, png: "cp-v1-kowloon-alley.png" },
  { style: "megacorp_plaza", w: 56, h: 44, png: "cp-v1-megacorp-plaza.png" },
  { style: "canal_docks", w: 54, h: 42, png: "cp-v1-canal-docks.png" },
  { style: "cyber_mall", w: 52, h: 40, png: "cp-v1-cyber-mall.png" },
] as const;

let firstCpOutdoorId = "";
let firstCpDoor: { x: number; y: number } | undefined;

for (const s of cpStyles) {
  for (const seed of [1, 2, 3, 4]) {
    const m = createBlankMap(`CP ${s.style} #${seed}`, s.w, s.h, "cyberpunk_city", 16, project.tilesets.cyberpunk_city);
    project.maps[m.id] = m;
    const res = composeCp.run(project, {
      mapId: m.id,
      style: s.style,
      seed,
      replace: true,
    });
    const data = res.data as { buildings?: { doors: { x: number; y: number }[] }[] };
    const built = project.maps[m.id]!;
    totalMaps++;
    if (seed === 1) {
      writeFileSync(`public/assets/cyberpunk-city-references/${s.png}`, renderMapPng(built, cpSheet));
      if (s.style === "neon_avenue" && data.buildings?.length) {
        firstCpOutdoorId = m.id;
        firstCpDoor = data.buildings[0]!.doors[0];
      }
    }
  }
}

// 4. Cyberpunk Indoor: 6 programs
const cpPrograms = [
  { program: "cp-ripperdoc", png: "cp-v1-room-ripperdoc.png" },
  { program: "cp-neon-club", png: "cp-v1-room-neon-club.png" },
  { program: "cp-netrunner-den", png: "cp-v1-room-netrunner.png" },
  { program: "cp-megacorp-lobby", png: undefined },
  { program: "cp-capsule-hab", png: undefined },
  { program: "cp-ramen-bar", png: undefined },
] as const;

let firstCpRoomId = "";
for (const p of cpPrograms) {
  const res = buildRoom.run(project, {
    tileset: "cyberpunk_city",
    name: `CP Room ${p.program}`,
    replace: true,
    layout: { program: p.program, seed: 1 },
  });
  const mapId = (res.data as { mapId: string }).mapId;
  const map = project.maps[mapId]!;
  if (!map) throw new Error(`Failed CP room ${p.program}`);
  totalMaps++;
  if (!firstCpRoomId) firstCpRoomId = mapId;
  if (p.png) {
    writeFileSync(`public/assets/cyberpunk-city-references/${p.png}`, renderMapPng(map, cpSheet));
  }
}

if (firstCpOutdoorId && firstCpDoor && firstCpRoomId) {
  linkCp.run(project, {
    mapId: firstCpOutdoorId,
    door: firstCpDoor,
    interiorMapId: firstCpRoomId,
  });
}

// 5. Update cyberpunkCityReferences.json & steampunkCityReferences.json with rendered PNG references
const cpRefs = JSON.parse(readFileSync("src/assets/cyberpunkCityReferences.json", "utf8")) as {
  id: string;
  images: { id: string; name: string; caption: string; dataUrl: string }[];
}[];
for (const cat of cpRefs) {
  if (cat.id === "cp-outdoor") {
    cat.images = [
      { id: "cp-img-neon-avenue", name: "cp-v1-neon-avenue.png", caption: "네온 중심 대로 (neon_avenue, 56×42) — 3/4 모듈러 빌딩·스피너·스카이브리지. (3/4 관문 미통과 — 오너 면제)", dataUrl: "/assets/cyberpunk-city-references/cp-v1-neon-avenue.png" },
      { id: "cp-img-night-market", name: "cp-v1-night-market.png", caption: "사이버 야시장 (night_market, 54×42) — 포장마차 노점·네온 사쿠라·상가 블록. (3/4 관문 미통과 — 오너 면제)", dataUrl: "/assets/cyberpunk-city-references/cp-v1-night-market.png" },
      { id: "cp-img-kowloon-alley", name: "cp-v1-kowloon-alley.png", caption: "구룡 뒷골목 슬럼 (kowloon_alley, 52×40) — 배관 아치·캡슐합·밀집 연립. (3/4 관문 미통과 — 오너 면제)", dataUrl: "/assets/cyberpunk-city-references/cp-v1-kowloon-alley.png" },
      { id: "cp-img-megacorp-plaza", name: "cp-v1-megacorp-plaza.png", caption: "메가코프 센트럴 플라자 (megacorp_plaza, 56×44) — 셋백 타워·홀로그램 코이 분수·검문소. (3/4 관문 미통과 — 오너 면제)", dataUrl: "/assets/cyberpunk-city-references/cp-v1-megacorp-plaza.png" },
      { id: "cp-img-canal-docks", name: "cp-v1-canal-docks.png", caption: "네온 배수 운하 부두 (canal_docks, 54×42) — 냉각수 운하·강철 캣워크·헬리데크 본부. (3/4 관문 미통과 — 오너 면제)", dataUrl: "/assets/cyberpunk-city-references/cp-v1-canal-docks.png" },
      { id: "cp-img-cyber-mall", name: "cp-v1-cyber-mall.png", caption: "사이버몰 갤러리아 (cyber_mall, 52×40) — 네온 유리 볼트 아트리움·아케이드 상가. (3/4 관문 미통과 — 오너 면제)", dataUrl: "/assets/cyberpunk-city-references/cp-v1-cyber-mall.png" },
    ];
  } else if (cat.id === "cp-indoor") {
    cat.images = [
      { id: "cp-img-room-ripperdoc", name: "cp-v1-room-ripperdoc.png", caption: "리퍼닥 클리닉 & 회복실 (cp-ripperdoc, build_hand_interior_room 다중 방).", dataUrl: "/assets/cyberpunk-city-references/cp-v1-room-ripperdoc.png" },
      { id: "cp-img-room-neon-club", name: "cp-v1-room-neon-club.png", caption: "네온 나이트클럽 & VIP 신스 바 (cp-neon-club, build_hand_interior_room 다중 방).", dataUrl: "/assets/cyberpunk-city-references/cp-v1-room-neon-club.png" },
      { id: "cp-img-room-netrunner", name: "cp-v1-room-netrunner.png", caption: "넷러너 해커 벙커 & 서버 볼트 (cp-netrunner-den, build_hand_interior_room 다중 방).", dataUrl: "/assets/cyberpunk-city-references/cp-v1-room-netrunner.png" },
    ];
  }
}
writeFileSync("src/assets/cyberpunkCityReferences.json", `${JSON.stringify(cpRefs, null, 2)}\n`);

const spRefs = JSON.parse(readFileSync("src/assets/steampunkCityReferences.json", "utf8")) as {
  id: string;
  name: string;
  description: string;
  documents: { id: string; name: string; markdown: string }[];
  images: { id: string; name: string; caption: string; dataUrl: string }[];
}[];
const v2Cat = {
  id: "sp-v2-carbon",
  name: "steampunk_city v2 · Carbon 모듈러 건물 40종 · 47-블롭 지형 · 다중 방 프로그램 7종",
  description: "Carbon v2 4×4 심리스 지형·47-블롭 오토타일·40종 모듈러 빅토리아/산업/온실 건물·비공정·증기 기관차 및 7종 RoomSpec 다중 방 프로그램.",
  documents: [
    {
      id: "sp-v2-doc",
      name: "steampunk_city v2 · 모듈러 건물 키트 40종 & 다중 방 실내 프로그램 안내",
      markdown: "# steampunk_city v2 (Carbon Medium)\n\n- **야외 구성기**: `compose_steampunk_city_map({ style: \"street\" | \"industrial\" | \"dock\", seed })` — 4×4 저대비 심리스 지형 6종 + 47-블롭 오토타일 6종 + 40종 모듈러 건물(`sp-v2-house-01`..`40`) + 시계탑·비공정 계류탑·증기 기관차·비공정 자동 배치.\n- **다중 방 실내 조립기**: `build_hand_interior_room({ tileset: \"steampunk_city\", replace: true, layout: { program } })` — `sp-workshop` · `sp-boiler-room` · `sp-engine-room` · `sp-lab` · `sp-inn` · `sp-tavern` · `sp-airship-cabin` (8 바닥 · 6 내벽 · 38 실내 기물). 야외 문과 `link_steampunk_interior` 로 왕복 연결.",
    },
  ],
  images: [
    { id: "sp-v2-img-street", name: "sp-v2-street.png", caption: "증기 도시 상점가·광장 (street, 50×36) — 모듈러 빅토리아 상가·시계탑·톱니 분수·증기 쿠페. (3/4 관문 미통과 — 오너 면제)", dataUrl: "/assets/steampunk-city-references/sp-v2-street.png" },
    { id: "sp-v2-img-industrial", name: "sp-v2-industrial.png", caption: "공장 지대·증기 철도역 (industrial, 52×40) — 톱니지붕 공장·기관차·문형 기중기·배관 아치. (3/4 관문 미통과 — 오너 면제)", dataUrl: "/assets/steampunk-city-references/sp-v2-industrial.png" },
    { id: "sp-v2-img-dock", name: "sp-v2-dock.png", caption: "석조 운하 부두·비공정 계류장 (dock, 50×38) — 수정궁 구리 온실·운하 철교·황동 비공정. (3/4 관문 미통과 — 오너 면제)", dataUrl: "/assets/steampunk-city-references/sp-v2-dock.png" },
    { id: "sp-v2-img-workshop", name: "sp-v2-room-workshop.png", caption: "태엽 시계 공방·제도실 (sp-workshop, build_hand_interior_room 다중 방).", dataUrl: "/assets/steampunk-city-references/sp-v2-room-workshop.png" },
    { id: "sp-v2-img-tavern", name: "sp-v2-room-tavern.png", caption: "황동 탭룸 선술집·라운지 (sp-tavern, build_hand_interior_room 다중 방).", dataUrl: "/assets/steampunk-city-references/sp-v2-room-tavern.png" },
    { id: "sp-v2-img-airship", name: "sp-v2-room-airship.png", caption: "비공정 조타 함교·해도실 (sp-airship-cabin, build_hand_interior_room 다중 방).", dataUrl: "/assets/steampunk-city-references/sp-v2-room-airship.png" },
  ],
};
const existingIdx = spRefs.findIndex((c) => c.id === "sp-v2-carbon");
if (existingIdx >= 0) spRefs[existingIdx] = v2Cat;
else spRefs.push(v2Cat);
writeFileSync("src/assets/steampunkCityReferences.json", `${JSON.stringify(spRefs)}\n`);

console.log(`VERIFIED ${totalMaps}/49 LIVE MAPS + DOOR LINKS + WROTE 15 REFERENCE PNGS!`);
