/**
 * 『폴른 스타』 전수 적대적 리뷰 & 플레이 검수 마감 패스.
 *
 * - applyFallenAdversarialPrePortraits: `fallenSpeakerBusts` 실행 직전에 남은 조연/순찰병/리노/참회자의 걷기 칩을
 *   공식 검토된 1:1 흉상 대응 칩으로 통일하고, 동일 인물의 이원화된 화자 표기("오스본" → "늙은 별지기 오스본")를 정규화한다.
 * - applyFallenAdversarialPolish: 모든 빌드 단계가 끝난 뒤(`assertExaminesReachable` 직전)
 *   조명 누락·광원 공백·막힌 착지·중복 그림자 페이지·천장 잔존 타일·물 대각선 이음새·가구 겹침·레터박스 대사 충돌·
 *   대화창 위치 튐·NPC 퇴장 연출·수납 개발 접두어("수납 · ")·34자 초과 줄바꿈을 일괄 정합화한다.
 */
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import { findSharedPortrait } from "@/assets/sharedPortraitAssets";
import { isPassable } from "@/project/collision";
import { isWaterChipsetTile } from "@/project/defaults/chipsetMapping";
import { isLakeAutotileTile } from "@/project/defaults/lakeAutotile";
import { passageMarkForTile } from "@/project/tilesetPassage";
import type { Command, EventPage, GameEvent, GameMap, MoveCommand, Project, TilesetDef } from "@/project/types";

type Exec = (project: Project, name: string, args: Record<string, unknown>) => unknown;
type Cell = { x: number; y: number };
type Rec = Record<string, unknown>;

function setEventSprite(event: GameEvent | undefined, textureId: string, characterIndex: number): void {
  if (!event) return;
  for (const page of event.pages ?? []) {
    if (!page.graphic?.sprite || page.graphic.transparent) continue;
    const direction = page.graphic.direction ?? "down";
    page.graphic = {
      ...page.graphic,
      sprite: { type: "bundled", id: textureId },
      direction,
      pattern: charsetFrameIndex({ characterIndex, direction, pattern: 1 }),
    };
  }
}

function walkCommandLists(root: Command[] | undefined, fn: (list: Command[]) => void): void {
  if (!Array.isArray(root)) return;
  fn(root);
  for (const cmd of root) {
    if (!cmd || typeof cmd !== "object") continue;
    const rec = cmd as unknown as Rec;
    for (const key of ["then", "else", "otherwise", "cancelBranch", "commands", "body", "victoryBranch", "defeatBranch", "escapeBranch"]) {
      if (Array.isArray(rec[key])) walkCommandLists(rec[key] as Command[], fn);
    }
    if (Array.isArray(rec.options)) {
      for (const opt of rec.options as { branch?: Command[]; commands?: Command[] }[]) {
        if (Array.isArray(opt?.branch)) walkCommandLists(opt.branch, fn);
        if (Array.isArray(opt?.commands)) walkCommandLists(opt.commands, fn);
      }
    }
    if (Array.isArray(rec.branches)) {
      for (const br of rec.branches as { commands?: Command[] }[]) {
        if (Array.isArray(br?.commands)) walkCommandLists(br.commands, fn);
      }
    }
  }
}

function allProjectCommandLists(project: Project, fn: (list: Command[], ctx: { map?: GameMap; event?: GameEvent; page?: EventPage }) => void): void {
  for (const map of Object.values(project.maps)) {
    for (const event of map.events ?? []) {
      for (const page of event.pages ?? []) {
        walkCommandLists(page.commands as Command[], (list) => fn(list, { map, event, page }));
      }
      walkCommandLists(event.commands as Command[], (list) => fn(list, { map, event }));
    }
  }
  for (const ce of project.commonEvents ?? []) {
    walkCommandLists(ce.commands as Command[], (list) => fn(list, {}));
  }
  for (const troop of project.database.troops ?? []) {
    for (const page of troop.battleEventPages ?? []) {
      walkCommandLists(page.commands as Command[], (list) => fn(list, {}));
    }
  }
}

function normalizeSpeakerAliases(project: Project): void {
  allProjectCommandLists(project, (list) => {
    for (const cmd of list) {
      if (cmd.kind !== "text") continue;
      const line = cmd as Command & { speaker?: string };
      const s = line.speaker?.trim();
      if (s === "오스본") line.speaker = "늙은 별지기 오스본";
      else if (s === "재의 회수자") delete line.speaker;
    }
  });
}

export function applyFallenAdversarialPrePortraits(project: Project): void {
  // 2막 감방의 리노·지하 3층 사슬 참회자·2막 순찰병 걷기 칩을 1:1 흉상 짝으로 맞춘다.
  setEventSprite(project.maps.fs2_cell?.events.find((e) => e.id === "ev_fs2_cell_rino"), "tex_easyrpg_charset_actor3", 6);
  setEventSprite(project.maps.fs_vault_b3?.events.find((e) => e.id === "ev_fs_b3_foe_levers"), "tex_oprn_charset_fantasy_people7", 3);
  setEventSprite(project.maps.fs_vault_b3?.events.find((e) => e.id === "ev_fs_b3_alarm_foe2"), "tex_oprn_charset_fantasy_people7", 3);
  for (const map of Object.values(project.maps)) {
    for (const event of map.events ?? []) {
      const nm = (event.name ?? "").trim();
      if (nm === "순찰병" || nm.startsWith("순찰병(")) {
        setEventSprite(event, "tex_oprn_charset_fantasy_people16", 0);
      }
    }
  }
  normalizeSpeakerAliases(project);
}

// ── 1. 조명 & 시각 공백 ───────────────────────────────────────────────────

function fixLightingAndVoids(project: Project): void {
  const snow1 = project.maps.map_snow_north_1;
  if (snow1 && !snow1.defaultLighting) {
    snow1.defaultLighting = { ambient: 0, color: "#000000", sources: [] } as unknown as GameMap["defaultLighting"];
  }
  for (const towerId of ["fs2_sky_tower", "fs2_sky_tower_f2"]) {
    const m = project.maps[towerId];
    if (m && !m.defaultLighting) {
      m.defaultLighting = {
        ambient: 0.25,
        color: "#101830",
        sources: [{ id: "player", at: "player", radius: 4, intensity: 0.5, color: "#ffd89a" }],
      } as unknown as GameMap["defaultLighting"];
    }
  }
  for (const darkId of ["fs_vault_gate", "fs2_cell", "map_snow_north_2", "fs2_sky_tower_f4", "fs2_frostford", "fs2_frostford_night", "fs2_ice_lake"]) {
    const m = project.maps[darkId];
    const lighting = m?.defaultLighting as { ambient?: number; sources?: Array<{ id?: string; at?: unknown; radius: number; intensity?: number; color?: string }> } | undefined;
    if (!lighting) continue;
    const sources = lighting.sources ?? (lighting.sources = []);
    const existing = sources.find(
      (s) => s.at === "player" || (typeof s.at === "object" && s.at !== null && (s.at as { kind?: unknown }).kind === "player"),
    );
    if (existing) {
      existing.at = "player";
      if (existing.radius < 3.2) existing.radius = 3.2;
      if ((existing.intensity ?? 0.4) <= 0) existing.intensity = 0.4;
    } else {
      sources.push({ id: "player_lantern", at: "player", radius: 3.6, intensity: 0.48, color: "#ffd89a" });
    }
  }
}

// ── 2. 그림자 페이지(page-setter-shadowed) & 이리스 캡슐 이름 ────────────────

function hasOnlySwitch(page: EventPage, switchId: string): boolean {
  const conds = page.conditions ?? [];
  return conds.length === 1 && conds[0]?.kind === "switch" && (conds[0] as { switchId?: string }).switchId === switchId && (conds[0] as { value?: boolean }).value !== false;
}

function fixShadowedPagesAndAbsentIris(project: Project): void {
  const irisField = project.maps.fs_forest?.events.find((e) => e.id === "ev_fs_iris_field");
  if (irisField?.pages) {
    irisField.pages = irisField.pages.filter((p) => !hasOnlySwitch(p, "sw_fs_iris_awake"));
  }
  const irisT4 = project.maps.fs2_sky_tower_f4?.events.find((e) => e.id === "ev_fs2_t4_iris");
  if (irisT4) {
    // 깨어난 뒤 이리스는 파티 동료로 주인공 곁을 걷는다 — 캡슐 이벤트 이름이 "이리스"면 숨은 캡슐을 무대 밖 화자로 오인한다.
    irisT4.name = "잠든 이리스";
    if (irisT4.pages) {
      irisT4.pages = irisT4.pages.filter((p) => !hasOnlySwitch(p, "sw_fs2_iris_wake"));
    }
  }
  const north1 = project.maps.map_field_north_1;
  if (north1) {
    for (const ev of north1.events ?? []) {
      if ((ev.id.startsWith("ev_chaser_") || ev.id === "ev_fs2_edge_bram") && ev.pages) {
        ev.pages = ev.pages.filter((p) => !hasOnlySwitch(p, "sw_fs2_b4_forest_edge"));
      }
    }
  }
}

// ── 3. 이동(transfer)·문·계단·도착 방향·이동 뒤 명령 ─────────────────────────

function tagDoorTileAt(project: Project, map: GameMap, x: number, y: number, labelHint: string): void {
  if (x < 0 || y < 0 || x >= map.width || y >= map.height) return;
  const ts = project.tilesets[map.tilesetId] as (TilesetDef & { tileMeta?: Record<number, { label?: string; tags?: string[]; role?: string; passage?: string } | null> | Array<{ label?: string; tags?: string[]; role?: string; passage?: string } | null> }) | undefined;
  if (!ts) return;
  const idx = y * map.width + x;
  const u = map.upperTiles[idx] ?? -1;
  const l = map.lowerTiles[idx] ?? -1;
  const targetTile = u >= 0 ? u : l;
  if (targetTile < 0) return;
  if (!ts.tileMeta) ts.tileMeta = [];
  const meta = ts.tileMeta as Record<number, { label?: string; tags?: string[]; role?: string; passage?: string } | null>;
  const cur = meta[targetTile] ?? {};
  const tags = new Set([...(cur.tags ?? []), "door", "입구"]);
  meta[targetTile] = {
    ...cur,
    label: cur.label && /문|입구|계단|door|gate|stair/iu.test(cur.label) ? cur.label : `${cur.label ? `${cur.label} · ` : ""}${labelHint}`,
    tags: [...tags],
  };
}

function fixTransfersAndDoors(project: Project): void {
  // (a) fs_vault → fs_vault_gate 막힌 착지 (15,2) → 통행 칸 (15,3)
  const vaultBack = project.maps.fs_vault?.events.find((e) => e.id === "ev_world_gate_1oxe6rn");
  if (vaultBack) {
    for (const pg of vaultBack.pages ?? []) {
      walkCommandLists(pg.commands as Command[], (list) => {
        for (const cmd of list) {
          if (cmd.kind === "transfer" && cmd.mapId === "fs_vault_gate" && cmd.x === 15 && cmd.y === 2) {
            cmd.y = 3;
            cmd.direction = "down";
          }
        }
      });
    }
  }

  // (b) fs_vault_b3 내려가는 계단통 앞 바닥 중복 트리거(y=28) 제거 & fs_vault_b4 착지 (14,31)→(14,32)
  const b3 = project.maps.fs_vault_b3;
  if (b3) {
    b3.events = b3.events.filter((e) => !["ev_fs_b3_down_0", "ev_fs_b3_down_2", "ev_fs_b3_down_4"].includes(e.id));
    for (const ev of b3.events) {
      if (!ev.id.startsWith("ev_fs_b3_down_")) continue;
      for (const pg of ev.pages ?? []) {
        for (const cmd of pg.commands ?? []) {
          if (cmd.kind === "transfer" && cmd.mapId === "fs_vault_b4" && cmd.x === 14 && cmd.y === 31) {
            cmd.y = 32;
            cmd.direction = "up";
          }
        }
      }
    }
  }

  // (c) fs2_fortress_f2 성벽 문 (19,6) → 문 그림 칸 (19,5), 착지 fs2_fort_court (17,14) → (17,15)
  const f2 = project.maps.fs2_fortress_f2;
  const wallDoor = f2?.events.find((e) => e.id === "ev_fs2_fort_wall_door");
  if (f2 && wallDoor && wallDoor.x === 19 && wallDoor.y === 6) {
    wallDoor.y = 5;
    for (const pg of wallDoor.pages ?? []) {
      pg.priority = "same";
      (pg as unknown as Rec).overlapForbidden = true;
      walkCommandLists(pg.commands as Command[], (list) => {
        for (const cmd of list) {
          if (cmd.kind === "transfer" && cmd.mapId === "fs2_fort_court" && cmd.x === 17 && cmd.y === 14) {
            const court = project.maps.fs2_fort_court;
            if (court && isPassable(project, court, 17, 15)) cmd.y = 15;
          }
        }
      });
    }
  }

  // (d) fs2_frostford_night 성문루 앞 (19,8)·(20,8) → 성문 그림 칸 (19,7)·(20,7)
  const fNight = project.maps.fs2_frostford_night;
  if (fNight) {
    for (const id of ["ev_world_gate_96aj4j", "ev_world_gate_96aj4j_b"]) {
      const g = fNight.events.find((e) => e.id === id);
      if (g && g.y === 8) {
        g.y = 7;
        for (const pg of g.pages ?? []) {
          pg.priority = "same";
          (pg as unknown as Rec).overlapForbidden = true;
        }
      }
    }
  }

  // (e) 실제 건축 입구·아치·동굴 어귀·설원 통나무집 문 타일에 door 메타 태그를 보강해 런타임(.play.json) 문 효과음과 정적 검사를 일치시킨다.
  for (const [mapId, x, y, label] of [
    ["fs_hub", 24, 19, "천문대 돌계단 입구"],
    ["fs_hub", 25, 19, "천문대 돌계단 입구"],
    ["fs2_fort_court", 34, 20, "요새 정문 입구"],
    ["fs2_fort_court", 35, 20, "요새 정문 입구"],
    ["fs2_fort_court", 36, 20, "요새 정문 입구"],
    ["fs2_fort_court", 17, 16, "성벽 망루 출입문"],
    ["fs2_fort_court", 35, 12, "북방 설원 관문 출구"],
    ["fs2_fort_court", 36, 12, "북방 설원 관문 출구"],
    ["fs2_ice_lake", 45, 10, "얼음 동굴 입구"],
    ["fs2_ice_lake", 46, 10, "얼음 동굴 입구"],
    ["fs2_frostford", 30, 46, "얼음등 여관 문"],
    ["fs2_frostford", 10, 51, "등 공방 문"],
    ["fs2_frostford", 26, 52, "어부 도윤의 집 문"],
    ["fs2_frostford", 12, 42, "하르마의 집 문"],
  ] as const) {
    const map = project.maps[mapId];
    if (map) tagDoorTileAt(project, map, x, y, label);
  }

  // (f) 승강 장치 도착 방향이 방금 탄 출구를 바라보던 3곳(scene-arrival-faces-exit) 교정
  for (const [mapId, evId, toDir] of [
    ["fs_vault_b4", "ev_fs_b4_lift_00", "up"],
    ["fs2_well_shaft", "ev_lift_fs2_well_shaft_42_23_00", "up"],
    ["fs2_obs_night", "ev_lift_fs2_obs_night_3_19_00", "up"],
  ] as const) {
    const ev = project.maps[mapId]?.events.find((e) => e.id === evId);
    for (const pg of ev?.pages ?? []) {
      walkCommandLists(pg.commands as Command[], (list) => {
        for (const cmd of list) {
          if (cmd.kind === "transfer") cmd.direction = toDir;
        }
      });
    }
  }

  // (g) transfer 뒤에 놓여 실행되지 않던 changeTile / showAnimation 을 transfer 직전으로 이동(scene-commands-after-transfer)
  allProjectCommandLists(project, (list) => {
    const tIdx = list.findIndex((c) => c.kind === "transfer");
    if (tIdx < 0 || tIdx === list.length - 1) return;
    const trailing = list.splice(tIdx + 1);
    const keepBefore: Command[] = [];
    const harmlessAfter: Command[] = [];
    for (const cmd of trailing) {
      if (cmd.kind === "wait" || (cmd.kind as string) === "comment") {
        harmlessAfter.push(cmd);
      } else {
        if (cmd.kind === "showAnimation") (cmd as { wait?: boolean }).wait = false;
        keepBefore.push(cmd);
      }
    }
    if (keepBefore.length > 0) list.splice(tIdx, 0, ...keepBefore);
    if (harmlessAfter.length > 0) list.push(...harmlessAfter);
  });
}

// ── 4. 천장 잔존 타일·바닥에 흘러내린 벽걸이·대각선 물 이음새 ────────────────

function ceilingTileSet(tileset: TilesetDef | undefined): Set<number> {
  const out = new Set<number>();
  if (!tileset) return out;
  const meta = (tileset as { tileMeta?: unknown }).tileMeta;
  const entries: Array<[number, { label?: string; tags?: readonly string[]; role?: string } | null | undefined]> = Array.isArray(meta)
    ? meta.map((m, i) => [i, m])
    : meta && typeof meta === "object"
      ? Object.entries(meta as Record<string, { label?: string; tags?: readonly string[]; role?: string }>).map(([k, v]) => [Number(k), v])
      : [];
  for (const [tile, m] of entries) {
    if (!m) continue;
    const text = `${m.label ?? ""} ${(m.tags ?? []).join(" ")}`;
    if (m.role === "ceiling" || /천장|ceiling/iu.test(text)) out.add(tile);
  }
  return out;
}

function fixCeilingAndWallHangings(project: Project): void {
  // fs_vault_b3 (14,12) 바닥으로 삐져나온 3칸짜리 별자리표 하단 정리
  const b3 = project.maps.fs_vault_b3;
  if (b3) {
    const idx = 12 * b3.width + 14;
    if (b3.upperTiles[idx] === 4539) b3.upperTiles[idx] = -1;
    if (b3.upperOverlayTiles && b3.upperOverlayTiles[idx] === 4167) b3.upperOverlayTiles[idx] = -1;
    const sp = (b3 as unknown as { structurePlacements?: Array<{ kitId?: string; x?: number; y?: number }> }).structurePlacements;
    if (Array.isArray(sp)) {
      (b3 as unknown as { structurePlacements: typeof sp }).structurePlacements = sp.filter(
        (entry) => !(entry.x === 14 && (entry.y === 10 || entry.y === 12)),
      );
    }
    for (const yy of [10, 11]) {
      const wi = yy * b3.width + 14;
      const u = b3.upperTiles[wi] ?? -1;
      const lbl = project.tilesets[b3.tilesetId]?.tileMeta?.[u]?.label ?? "";
      if (/별자리표/u.test(lbl)) b3.upperTiles[wi] = -1;
    }
  }

  for (const map of Object.values(project.maps)) {
    const ts = project.tilesets[map.tilesetId];
    const ceil = ceilingTileSet(ts);
    if (ceil.size === 0) continue;
    const W = map.width;
    const H = map.height;
    const n = W * H;
    const lower = map.lowerTiles;
    if (!lower || !lower.some((t) => ceil.has(t))) continue;

    // ① 천장 칸 위에 얹힌 비천장 오버레이 제거
    for (let i = 0; i < n; i += 1) {
      if (!ceil.has(lower[i] ?? -1)) continue;
      if (map.lowerOverlayTiles && !ceil.has(map.lowerOverlayTiles[i] ?? -1)) map.lowerOverlayTiles[i] = -1;
      if (!ceil.has(map.upperTiles[i] ?? -1)) map.upperTiles[i] = -1;
      if (map.upperOverlayTiles && !ceil.has(map.upperOverlayTiles[i] ?? -1)) map.upperOverlayTiles[i] = -1;
    }

    // ② 방 밖 천장 띠에 고립된 통행 바닥 성분 제거
    const passTable = ts?.passability;
    const pass = new Uint8Array(n);
    for (let i = 0; i < n; i += 1) {
      const p = passTable?.[lower[i] ?? -1];
      pass[i] = p && (p.up || p.down || p.left || p.right) ? 1 : 0;
    }
    const anchors = new Set<number>((map.events ?? []).map((e) => e.y * W + e.x));
    if (project.startMapId === map.id && project.startPos) anchors.add(project.startPos.y * W + project.startPos.x);
    const seen = new Uint8Array(n);
    const comps: number[][] = [];
    for (let s = 0; s < n; s += 1) {
      if (!pass[s] || seen[s]) continue;
      const stack = [s];
      seen[s] = 1;
      const cells: number[] = [];
      while (stack.length) {
        const i = stack.pop()!;
        cells.push(i);
        const x = i % W;
        const y = Math.floor(i / W);
        for (const [nx, ny] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]] as const) {
          if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
          const j = ny * W + nx;
          if (pass[j] && !seen[j]) {
            seen[j] = 1;
            stack.push(j);
          }
        }
      }
      comps.push(cells);
    }
    const main = comps.reduce((a, c) => (c.length > a.length ? c : a), [] as number[]);
    const defaultCeil = lower.find((t) => ceil.has(t)) ?? -1;
    for (const c of comps) {
      if (c === main || c.some((i) => anchors.has(i))) continue;
      let neighborCeil = defaultCeil;
      const touchesCeil = c.some((i) => {
        const x = i % W;
        const y = Math.floor(i / W);
        for (const [nx, ny] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]] as const) {
          if (nx >= 0 && ny >= 0 && nx < W && ny < H && ceil.has(lower[ny * W + nx] ?? -1)) {
            neighborCeil = lower[ny * W + nx]!;
            return true;
          }
        }
        return false;
      });
      if (!touchesCeil || neighborCeil < 0) continue;
      for (const i of c) {
        lower[i] = neighborCeil;
        if (map.lowerOverlayTiles) map.lowerOverlayTiles[i] = -1;
        map.upperTiles[i] = -1;
        if (map.upperOverlayTiles) map.upperOverlayTiles[i] = -1;
      }
    }
  }
}

function waterSetFor(tileset: TilesetDef | undefined): Set<number> {
  const out = new Set<number>();
  if (!tileset) return out;
  const meta = (tileset as { tileMeta?: unknown }).tileMeta;
  const entries: Array<[number, { label?: string; tags?: readonly string[]; role?: string } | null | undefined]> = Array.isArray(meta)
    ? meta.map((m, i) => [i, m])
    : meta && typeof meta === "object"
      ? Object.entries(meta as Record<string, { label?: string; tags?: readonly string[]; role?: string }>).map(([k, v]) => [Number(k), v])
      : [];
  for (const [tile, m] of entries) {
    if (isWaterChipsetTile(tile) || isLakeAutotileTile(tile)) {
      out.add(tile);
      continue;
    }
    if (!m) continue;
    const text = `${m.label ?? ""} ${(m.tags ?? []).join(" ")}`;
    if (/(?:^|\s)(?:물|강|호수|바다|연못|수면|water|river|lake|sea|pond)(?:\s|$)/iu.test(text)) out.add(tile);
  }
  for (const g of tileset.autotileGroups ?? []) {
    if (/water|lake|river|물|호수|강/iu.test(`${g.id} ${g.name ?? ""}`)) {
      for (const t of g.memberTileIds ?? []) out.add(t);
    }
  }
  return out;
}

function fixVaultB4WaterSeams(project: Project): void {
  const map = project.maps.fs_vault_b4;
  if (!map) return;
  const ts = project.tilesets[map.tilesetId];
  const waters = waterSetFor(ts);
  if (waters.size === 0) return;
  const W = map.width;
  const H = map.height;
  const isWater = (x: number, y: number): boolean => {
    const i = y * W + x;
    return (map.upperTiles[i] ?? -1) < 0 && waters.has(map.lowerTiles[i] ?? -1);
  };
  for (let pass = 0; pass < 4; pass += 1) {
    let changed = false;
    for (let y = 0; y < H - 1; y += 1) {
      for (let x = 0; x < W - 1; x += 1) {
        const a = isWater(x, y);
        const b = isWater(x + 1, y);
        const c = isWater(x, y + 1);
        const d = isWater(x + 1, y + 1);
        if (a && d && !b && !c) {
          // 비물 칸(b 또는 c)의 바닥 타일로 돌출된 물 모서리 하나를 메워 통행로를 해치지 않고 직교 해안선으로 다듬는다.
          const landTile = map.lowerTiles[y * W + (x + 1)]!;
          const degA = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([dx, dy]) => x + dx! >= 0 && y + dy! >= 0 && x + dx! < W && y + dy! < H && isWater(x + dx!, y + dy!)).length;
          const target = degA <= 1 ? y * W + x : (y + 1) * W + (x + 1);
          map.lowerTiles[target] = landTile;
          changed = true;
        } else if (!a && !d && b && c) {
          const landTile = map.lowerTiles[y * W + x]!;
          const degB = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([dx, dy]) => x + 1 + dx! >= 0 && y + dy! >= 0 && x + 1 + dx! < W && y + dy! < H && isWater(x + 1 + dx!, y + dy!)).length;
          const target = degB <= 1 ? y * W + (x + 1) : (y + 1) * W + x;
          map.lowerTiles[target] = landTile;
          changed = true;
        }
      }
    }
    if (!changed) break;
  }
}

// ── 5. 인물 가구 겹침·머리 위 소품·일어서기·보스 크기 ───────────────────────

function isCleanStandingCell(project: Project, map: GameMap, x: number, y: number, selfId: string): boolean {
  if (x < 1 || y < 1 || x >= map.width - 1 || y >= map.height - 1) return false;
  if (!isPassable(project, map, x, y)) return false;
  const ts = project.tilesets[map.tilesetId];
  const idx = y * map.width + x;
  const u = map.upperTiles[idx] ?? -1;
  if (u >= 0 && ts?.priority?.[u] === "upper") return false;
  if (y > 0 && ts) {
    const aboveIdx = (y - 1) * map.width + x;
    for (const t of [map.upperTiles[aboveIdx], map.upperOverlayTiles?.[aboveIdx]]) {
      if (t !== undefined && t >= 0 && passageMarkForTile(ts, t) === "star") return false;
    }
  }
  if ((map.events ?? []).some((e) => e.id !== selfId && e.x === x && e.y === y)) return false;
  return true;
}

function fixFurnitureAndStanding(project: Project): void {
  // 계산대·높은 책장 뒤에 고정되어 서 있는 상점 주인/상자는 카운터 상단 오버행보다 앞에 그려지도록 priority:"above" 로 둔다.
  for (const [mapId, evId] of [
    ["fs_inn", "ev_fs_inn_keeper"],
    ["fs_apothecary", "ev_fs_apothecary"],
    ["fs_bakery_home", "ev_fs_baker_husband"],
    ["fs_smithy", "ev_fs_smith"],
    ["fs2_smithy_night", "ev_fs2_smithy_rohan"],
    ["fs2_sky_tower_f2", "ev_fs2_t2_chest"],
  ] as const) {
    const ev = project.maps[mapId]?.events.find((e) => e.id === evId);
    for (const pg of ev?.pages ?? []) {
      if (pg.graphic && !pg.graphic.transparent && (pg.graphic.sprite || pg.graphic.appearanceId)) {
        pg.priority = "above";
        (pg as unknown as Rec).overlapForbidden = true;
      }
    }
  }

  // 하넬 — 해도 탁자 오버행 (12,12) 에서 붉은 융단 위 깨끗한 바닥 칸으로 한 칸 이동
  const obs = project.maps.fs_observatory;
  const hanel = obs?.events.find((e) => e.id === "ev_fs_hanel");
  if (obs && hanel) {
    const spot = [{ x: 14, y: 12 }, { x: 13, y: 12 }, { x: 15, y: 12 }, { x: 12, y: 13 }]
      .find((c) => isCleanStandingCell(project, obs, c.x, c.y, hanel.id));
    if (spot) {
      hanel.x = spot.x;
      hanel.y = spot.y;
    }
  }

  // 그 외 가구·나무·석상·깃발 오버행 위에 서 있던 인물/필드 적을 인접한 깨끗한 바닥 칸으로 이동
  for (const map of Object.values(project.maps)) {
    const ts = project.tilesets[map.tilesetId];
    if (!ts) continue;
    for (const ev of map.events ?? []) {
      const visiblePages = (ev.pages ?? []).filter(
        (p) => p.graphic && !p.graphic.transparent && (p.graphic.sprite || p.graphic.appearanceId) && p.priority !== "above",
      );
      if (visiblePages.length === 0) continue;
      if (isCleanStandingCell(project, map, ev.x, ev.y, ev.id)) continue;
      let best: Cell | undefined;
      for (let r = 1; r <= 3 && !best; r += 1) {
        for (let dy = -r; dy <= r && !best; dy += 1) {
          for (let dx = -r; dx <= r && !best; dx += 1) {
            if (Math.abs(dx) + Math.abs(dy) !== r) continue;
            if (isCleanStandingCell(project, map, ev.x + dx, ev.y + dy, ev.id)) {
              best = { x: ev.x + dx, y: ev.y + dy };
            }
          }
        }
      }
      if (best) {
        ev.x = best.x;
        ev.y = best.y;
      }
    }
  }

  // 의자·소품 인접 칸에서 출발하는 컷신 걷기 경로(ev_fs2_top_bram, ev_fs_kid)를 setThrough 로 감싸 첫걸음 막힘을 방지
  for (const [mapId, targetActorId] of [
    ["fs2_sky_tower_top", "ev_fs2_top_bram"],
    ["fs_hub", "ev_fs_kid"],
  ] as const) {
    const map = project.maps[mapId];
    if (!map) continue;
    for (const ev of map.events ?? []) {
      for (const pg of ev.pages ?? []) {
        walkCommandLists(pg.commands as Command[], (list) => {
          for (const cmd of list) {
            if (cmd.kind !== "moveEvent" || cmd.eventId !== targetActorId || !cmd.route?.moves?.length) continue;
            if (cmd.route.repeat) continue;
            const moves = cmd.route.moves;
            if (!moves.some((m) => m?.kind === "move")) continue;
            if (moves[0]?.kind === "setThrough") continue;
            cmd.route.moves = [
              { kind: "setThrough", enabled: true } as MoveCommand,
              ...moves,
              { kind: "setThrough", enabled: false } as MoveCommand,
            ];
          }
        });
      }
    }
  }

  // 우물 밑 눈먼 영주 3×2 footprint 대비 스프라이트 배율 2 → 2.5 보정(scene-boss-sprite-small)
  const wellBeast = project.maps.fs2_well_shaft?.events.find((e) => e.id === "ev_fs2_well_beast");
  for (const pg of wellBeast?.pages ?? []) {
    if (pg.graphic?.sprite && !pg.graphic.transparent) {
      pg.graphic = { ...pg.graphic, scale: 2.5 };
    }
  }
}

// ── 6. 레터박스 대사 충돌·대화창 위치 통일·원거리 호출·화자 시선·퇴장 ─────────

function fixCutsceneDialogueAndVanish(project: Project): void {
  // (a) 대사가 있는 이벤트 페이지에서는 레터박스 띠를 쓰지 않아 대화창이 위로 밀려 올라가지 않게 한다(scene-letterbox-dialogue).
  for (const map of Object.values(project.maps)) {
    for (const ev of map.events ?? []) {
      for (const pg of ev.pages ?? []) {
        let hasText = false;
        walkCommandLists(pg.commands as Command[], (list) => {
          if (list.some((c) => c.kind === "text")) hasText = true;
        });
        if (!hasText) continue;
        walkCommandLists(pg.commands as Command[], (list) => {
          for (let i = list.length - 1; i >= 0; i -= 1) {
            const c = list[i]!;
            if (c.kind === "m2Command" && c.commandId === "m2-202-screen-effect") {
              const eff = String((c.fields as Rec | undefined)?.effect ?? "");
              if (eff === "letterbox" || eff === "clearLetterbox") {
                list.splice(i, 1);
              }
            }
          }
        });
      }
    }
  }

  // (b) 대화창 위치 통일(scene-dialogue-position-mixed / scene-dialogue-position-jump): 모든 대사 창 위치를 bottom 으로 일원화.
  allProjectCommandLists(project, (list) => {
    for (let i = 0; i < list.length; i += 1) {
      const cmd = list[i]!;
      if (cmd.kind === "displayTextSettings") {
        list[i] = { ...cmd, position: "bottom", preventObscuringPlayer: false } as Command;
      } else if (cmd.kind === "text" && cmd.position) {
        const next = { ...cmd } as Command & { position?: unknown };
        delete next.position;
        list[i] = next as Command;
      }
    }
  });
  const startEv = project.maps.fs_hub?.events.find((e) => e.id === "ev_fs_event");
  const startCmds = startEv?.pages?.[0]?.commands;
  if (startCmds && !startCmds.some((c) => c.kind === "displayTextSettings")) {
    startCmds.unshift({ kind: "displayTextSettings", position: "bottom", preventObscuringPlayer: false } as Command);
  }

  // (c) 원거리 외침/호출 대사 3곳에 calling: true 부여(scene-talk-far)
  for (const [mapId, evId, speakerMatch] of [
    ["fs2_cell", "ev_fs2_cell_director", /리노/u],
    ["fs2_obs_night", "ev_fs2_obs_call", /하넬/u],
    ["fs2_sky_tower_top", "ev_fs2_top_collector", /발렌/u],
  ] as const) {
    const ev = project.maps[mapId]?.events.find((e) => e.id === evId);
    for (const pg of ev?.pages ?? []) {
      walkCommandLists(pg.commands as Command[], (list) => {
        for (const cmd of list) {
          if (cmd.kind === "text" && speakerMatch.test(String(cmd.speaker ?? ""))) {
            (cmd as Command & { calling?: boolean }).calling = true;
          }
        }
      });
    }
  }

  // (d) 추락지 발렌 첫 대사 시선(scene-speaker-faces-away): 선봉 병사를 돌아보며 말한 뒤 주인공 쪽(up)으로 고개를 돌린다.
  const valenCrash = project.maps.fs_forest?.events.find((e) => e.id === "ev_fs_valen_crash");
  for (const pg of valenCrash?.pages ?? []) {
    walkCommandLists(pg.commands as Command[], (list) => {
      const idx = list.findIndex(
        (c) => c.kind === "text" && /쇠 긁는 소리를 쫓아왔더니/u.test(String((c as { body?: string }).body ?? "")),
      );
      if (idx < 0) return;
      // changeFace 가 바로 앞에 있으면 그 앞에 turn left 를 넣고, 전투 개시 직전에 turn up 을 넣는다.
      const insertAt = idx > 0 && list[idx - 1]?.kind === "changeFace" ? idx - 1 : idx;
      list.splice(insertAt, 0, {
        kind: "moveEvent",
        eventId: "ev_fs_valen_crash",
        route: { moves: [{ kind: "turn", dir: "left" }], repeat: false, wait: false, skippable: true },
      } as unknown as Command);
      const labelIdx = list.findIndex((c, j) => j > insertAt && c.kind === "label");
      if (labelIdx > 0) {
        list.splice(labelIdx, 0, {
          kind: "moveEvent",
          eventId: "ev_fs_valen_crash",
          route: { moves: [{ kind: "turn", dir: "up" }], repeat: false, wait: false, skippable: true },
        } as unknown as Command);
      }
    });
  }

  // (e) fs2_cell 리노 계단 퇴장(scene-npc-vanish-short): 출구 한 칸 앞(7,7)이 아니라 계단 칸(7,6)까지 한 걸음 더 올라가 사라진다.
  const cellDirector = project.maps.fs2_cell?.events.find((e) => e.id === "ev_fs2_cell_director");
  for (const pg of cellDirector?.pages ?? []) {
    walkCommandLists(pg.commands as Command[], (list) => {
      for (const cmd of list) {
        if (cmd.kind !== "moveEvent" || cmd.eventId !== "ev_fs2_cell_rino" || !cmd.route?.moves) continue;
        const moves = cmd.route.moves as Array<{ kind?: string; dir?: string; delta?: number }>;
        if (moves.some((m) => m?.kind === "changeOpacity" && (m.delta ?? 0) < 0)) {
          const firstFade = moves.findIndex((m) => m?.kind === "changeOpacity");
          moves.splice(firstFade, 0, { kind: "move", dir: "up" });
        }
      }
    });
  }

  // (f) 출구 아닌 자리에서 불투명도 0 으로 사라지거나 페이드 없이 꺼지던 장면(scene-npc-vanish 10곳) 정리
  for (const [mapId, actorIds] of [
    ["fs2_hub_night", ["ev_fs2_hub_bram"]],
    ["map_field_north_1", ["ev_chaser_42906aaa-8950-40c6-bca7-76adfd443ba3", "ev_chaser_af3bc09f-1fc9-425c-b47f-901b02f137ce", "ev_fs2_edge_bram"]],
  ] as const) {
    const map = project.maps[mapId];
    if (!map) continue;
    const targets = new Set<string>(actorIds);
    for (const ev of map.events ?? []) {
      for (const pg of ev.pages ?? []) {
        walkCommandLists(pg.commands as Command[], (list) => {
          for (const cmd of list) {
            if (cmd.kind !== "moveEvent" || !cmd.eventId || !targets.has(cmd.eventId) || !cmd.route?.moves) continue;
            cmd.route.moves = cmd.route.moves.filter(
              (m) => !(m?.kind === "changeOpacity" && ((m as { delta?: number }).delta ?? 0) < 0),
            );
          }
        });
      }
    }
  }

  const fadeCmd = (effect: "fadeOut" | "fadeIn", durationMs = 260): Command =>
    ({ kind: "m2Command", commandId: "m2-202-screen-effect", fields: { effect, value: "", durationMs } } as unknown as Command);

  for (const mapId of ["fs_hub", "fs2_hub_night", "fs2_well_shaft", "map_field_north_1", "fs2_frostford_night", "fs2_sky_tower"]) {
    const map = project.maps[mapId];
    if (!map) continue;
    const hideSwitches = new Set<string>();
    for (const ev of map.events ?? []) {
      const pages = ev.pages ?? [];
      const hasVisible = pages.some((p) => p.graphic && !p.graphic.transparent && (p.graphic.sprite || p.graphic.appearanceId));
      if (!hasVisible) continue;
      for (const p of pages) {
        const vis = Boolean(p.graphic && !p.graphic.transparent && (p.graphic.sprite || p.graphic.appearanceId));
        if (vis) continue;
        for (const c of p.conditions ?? []) {
          if (c.kind === "switch" && (c as { value?: boolean }).value !== false && (c as { switchId?: string }).switchId) {
            hideSwitches.add((c as { switchId: string }).switchId);
          }
        }
      }
    }
    if (hideSwitches.size === 0) continue;
    for (const ev of map.events ?? []) {
      for (const pg of ev.pages ?? []) {
        const wrapInList = (list: Command[], initialBlack = false): void => {
          let black = initialBlack;
          for (let i = 0; i < list.length; i += 1) {
            const c = list[i]!;
            if (c.kind === "transfer") return;
            if (c.kind === "m2Command") {
              const key = `${c.commandId} ${String((c.fields as Rec | undefined)?.effect ?? "")}`;
              if (/fade-?out|hide-screen|m2-044/iu.test(key)) black = true;
              if (/fade-?in|show-screen|m2-045/iu.test(key)) black = false;
            }
            if (c.kind === "setSwitch" && c.value === true && hideSwitches.has(c.switchId) && !black) {
              // 바로 뒤에 transfer 가 오면 transfer 자체 페이드로 넘어가므로 fadeOut 만 앞에 둔다.
              const nextIsTransfer = list.slice(i + 1, i + 4).some((n) => n.kind === "transfer" || n.kind === "triggerEnding");
              list.splice(i, 0, fadeCmd("fadeOut", 240));
              i += 1;
              if (!nextIsTransfer) {
                list.splice(i + 1, 0, fadeCmd("fadeIn", 240));
                i += 1;
              } else {
                black = true;
              }
              continue;
            }
            const rec = c as unknown as Rec;
            for (const key of ["then", "else", "otherwise", "cancelBranch", "commands", "body", "victoryBranch", "defeatBranch", "escapeBranch"]) {
              if (Array.isArray(rec[key])) wrapInList(rec[key] as Command[], black);
            }
            if (Array.isArray(rec.options)) {
              for (const opt of rec.options as { branch?: Command[]; commands?: Command[] }[]) {
                if (Array.isArray(opt?.branch)) wrapInList(opt.branch, black);
                if (Array.isArray(opt?.commands)) wrapInList(opt.commands, black);
              }
            }
          }
        };
        if (Array.isArray(pg.commands)) wrapInList(pg.commands as Command[], false);
      }
    }
  }
}

// ── 7. 수납 이벤트 노출 이름 정리 & 34자 초과 대사 줄바꿈 ───────────────────

function wrapLongKoreanLine(line: string, limit = 34): string {
  if (line.length <= limit) return line;
  const target = Math.floor(line.length / 2);
  let best = -1;
  let bestDist = Infinity;
  for (let i = 8; i <= line.length - 6; i += 1) {
    if (line[i] === " ") {
      const leftLen = i;
      const rightLen = line.length - i - 1;
      if (leftLen <= limit && rightLen <= limit) {
        const d = Math.abs(i - target);
        if (d < bestDist) {
          bestDist = d;
          best = i;
        }
      }
    }
  }
  if (best >= 0) {
    return `${line.slice(0, best)}\n${line.slice(best + 1)}`;
  }
  // 공백만으로 34자 이하 두 줄이 안 나오면 가장 가까운 공백에서 먼저 자른 뒤 재귀 분할한다.
  for (let i = Math.min(limit, line.length - 1); i >= 8; i -= 1) {
    if (line[i] === " ") {
      return `${line.slice(0, i)}\n${wrapLongKoreanLine(line.slice(i + 1), limit)}`;
    }
  }
  return line;
}

function fixExposedEventNamesAndLongLines(project: Project): void {
  for (const map of Object.values(project.maps)) {
    for (const ev of map.events ?? []) {
      if (typeof ev.name === "string" && ev.name.startsWith("수납 · ")) {
        ev.name = ev.name.slice("수납 · ".length).trim();
      } else if (typeof ev.name === "string" && ev.name.includes("·") && ev.name.startsWith("전환 지점")) {
        ev.name = ev.name.replaceAll("·", "과 ");
      } else if (ev.name === "렌즈 대기실의 어둠(길목)") {
        ev.name = "짙은 어둠";
      } else if (ev.name === "얼음 틈 (건너편)") {
        ev.name = "건너편 얼음 틈";
      }
    }
  }
  allProjectCommandLists(project, (list) => {
    let curFace = "";
    for (const cmd of list) {
      if (cmd.kind === "changeFace") {
        curFace = String((cmd as { resourceId?: string }).resourceId ?? "");
        continue;
      }
      if (cmd.kind !== "text" || typeof cmd.body !== "string") continue;
      const emotion = (cmd as { emotion?: string }).emotion;
      if (emotion && curFace) {
        const shared = findSharedPortrait(curFace);
        if (shared && !findSharedPortrait(`${shared.setId}-${shared.mode}-${emotion}`)) {
          delete (cmd as { emotion?: string }).emotion;
        }
      }
      const lines = cmd.body.split("\n");
      if (lines.some((l) => l.length > 34)) {
        cmd.body = lines.map((l) => wrapLongKoreanLine(l, 34)).join("\n");
      }
    }
  });
}

export function applyFallenAdversarialPolish(project: Project, _exec?: Exec): void {
  // 출발 시 하넬이 여정용 회복약 6개를 챙겨 준다(상점을 들르지 않고 지하 4층 달빛의 용까지 직행해도 회복 수단이 있게).
  const hanel = project.maps.fs_observatory?.events.find((e) => e.id === "ev_fs_hanel");
  for (const pg of hanel?.pages ?? []) {
    walkCommandLists(pg.commands as Command[], (list) => {
      const idx = list.findIndex((c) => c.kind === "setSwitch" && (c as { switchId?: string }).switchId === "sw_fs_main_started" && (c as { value?: boolean }).value === true);
      if (idx >= 0 && !list.some((c) => c.kind === "changeItem" && (c as { itemId?: string }).itemId === "item_potion")) {
        list.splice(idx + 1, 0, { kind: "changeItem", itemId: "item_potion", op: "+=", amount: 6 } as unknown as Command);
      }
    });
  }
  normalizeSpeakerAliases(project);
  fixLightingAndVoids(project);
  fixShadowedPagesAndAbsentIris(project);
  fixTransfersAndDoors(project);
  fixCeilingAndWallHangings(project);
  fixVaultB4WaterSeams(project);
  fixFurnitureAndStanding(project);
  fixCutsceneDialogueAndVanish(project);
  fixExposedEventNamesAndLongLines(project);
}
