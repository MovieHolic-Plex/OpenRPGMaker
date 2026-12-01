/**
 * 구조물 킷 의미 좌표(parts) 및 통행성 행렬(passage) 단일 읽기·적용 모듈.
 *
 * 다음 에이전트·조수·일괄 매핑 스크립트가 같은 규칙 하나만 읽도록 통일한다:
 * - 통행성 1글자 규약 = `ObjectSpecV1.passage` (`src/project/objectSpec.ts` `OBJECT_SPEC_PASSAGE_CHARS`):
 *     `.` = 밟고 지나감 (○)
 *     `X` = 막힘/충돌 (×)
 *     `*` = 캐릭터 위로 그려지며 뒤로 통과 가능 (★, 나무 수관·지붕 처마)
 *     ` ` = 빈 칸(타일 없음)
 * - 부위(`StructureKitPart`):
 *     `entrance` — 건물·문·계단 출입구. 트리거 칸은 항상 맨 아랫줄 `dy + h - 1`, 접근 칸은 `approach ?? (dx, dy + h)`.
 *     `interact` — 카운터 전면·자판기·간판·화덕·모루 등 조사 대상 칸. 접근 칸은 `approach ?? (dx, dy + h)`.
 *     `keeper`   — 카운터·가판대 뒤 점원/주인 NPC 자리.
 *     `seat`     — 의자·벤치·침대 등 앉거나 눕는 칸.
 *     `board`    — 마차·배·차량 탑승 칸.
 *     `sign` · `anchor` · `window` — 간판·기준점·창문.
 */
import { passageMarkForTile, setPassageMark } from "./tilesetPassage";
import type { Dir, SectionStructureKitDef, StructureKitPart, StructureKitPartKind, TilesetDef } from "./types";

export const KIT_SEMANTICS_SCHEMA = "oprn-object-semantics/1" as const;

export const KIT_PASSAGE_LEGEND = {
  ".": "walkable floor (○)",
  "X": "solid / blocked (×)",
  "*": "overhead walk-behind, rendered above player (★ — tree canopy, roof eaves)",
  " ": "empty cell (no tile)",
} as const;

export interface ResolvedKitPart {
  readonly id: string;
  readonly kind: StructureKitPartKind;
  /** 이벤트·트리거 기준 절대 좌표 (entrance 는 문 맨 아랫줄 dy + h - 1). */
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
  /** 플레이어가 걸어서 서는 접근·착지 절대 좌표. */
  readonly front?: { readonly x: number; readonly y: number };
  readonly facing?: Dir;
  readonly note: string;
}

const DEFAULT_SOUTH_FRONT_KINDS: ReadonlySet<StructureKitPartKind> = new Set([
  "entrance",
  "interact",
  "board",
  "sign",
]);

/** 킷의 상대 부위 목록(`parts`)을 맵 절대 좌표로 해석한다. */
export function resolveKitParts(
  kit: Pick<SectionStructureKitDef, "width" | "height" | "parts">,
  origin: { readonly x: number; readonly y: number },
  repeatX = 1,
  repeatY = 1,
): ResolvedKitPart[] {
  const parts = kit.parts ?? [];
  if (parts.length === 0) return [];
  const out: ResolvedKitPart[] = [];
  for (let ry = 0; ry < repeatY; ry += 1) {
    for (let rx = 0; rx < repeatX; rx += 1) {
      const bx = origin.x + rx * kit.width;
      const by = origin.y + ry * kit.height;
      for (const part of parts) {
        const w = Math.max(1, part.w ?? 1);
        const h = Math.max(1, part.h ?? 1);
        const isEntrance = part.kind === "entrance";
        const x = bx + part.dx;
        const y = isEntrance ? by + part.dy + h - 1 : by + part.dy;
        const front = part.approach
          ? { x: bx + part.approach.dx, y: by + part.approach.dy }
          : DEFAULT_SOUTH_FRONT_KINDS.has(part.kind)
            ? { x, y: by + part.dy + h }
            : undefined;
        out.push({
          id: part.id,
          kind: part.kind,
          x,
          y,
          width: w,
          height: isEntrance ? 1 : h,
          ...(front ? { front } : {}),
          ...(part.facing ? { facing: part.facing } : {}),
          note: part.note ?? "",
        });
      }
    }
  }
  return out;
}

/** 타일셋의 실제 `passability`·`priority`에서 킷의 `ObjectSpecV1` 통행 문자열 배열(`.X* `)을 뽑는다. */
export function kitPassageGrid(tileset: TilesetDef, kit: Pick<SectionStructureKitDef, "width" | "height" | "rows">): string[] {
  const out: string[] = [];
  for (let y = 0; y < kit.height; y += 1) {
    const row = kit.rows[y];
    let line = "";
    for (let x = 0; x < kit.width; x += 1) {
      const tile = [row?.upperTiles?.[x], row?.tiles?.[x]]
        .find((id): id is number => typeof id === "number" && id >= 0);
      if (tile === undefined) {
        line += " ";
        continue;
      }
      const mark = passageMarkForTile(tileset, tile);
      line += mark === "star" ? "*" : mark === "o" ? "." : "X";
    }
    out.push(line);
  }
  return out;
}

/**
 * 통행 행렬(`.X* `)을 타일셋의 `passability`·`priority`에 반영한다.
 * 다른 킷과 공유되는 타일은 `allowSharedTiles: true` 일 때만 바꾼다(기본 false: 안전한 보수적 적용).
 */
export function applyPassageGridToTileset(
  tileset: TilesetDef,
  kit: SectionStructureKitDef,
  grid: readonly string[],
  options: { readonly allowSharedTiles?: boolean } = {},
): { readonly updatedTiles: number; readonly skippedShared: number } {
  if (grid.length !== kit.height) {
    throw new Error(`passage grid height mismatch for ${kit.id}: expected ${kit.height}, got ${grid.length}`);
  }
  const shared = new Set<number>();
  if (!options.allowSharedTiles) {
    for (const other of tileset.structureKits ?? []) {
      if (other.id === kit.id) continue;
      for (const row of other.rows ?? []) {
        for (const arr of [row.tiles, row.upperTiles]) {
          for (const t of arr ?? []) if (typeof t === "number" && t >= 0) shared.add(t);
        }
      }
    }
  }
  let updatedTiles = 0;
  let skippedShared = 0;
  const touched = new Set<number>();
  for (let y = 0; y < kit.height; y += 1) {
    const line = grid[y] ?? "";
    const row = kit.rows[y];
    for (let x = 0; x < kit.width; x += 1) {
      const ch = line[x];
      if (ch !== "." && ch !== "X" && ch !== "*") continue;
      const tile = [row?.upperTiles?.[x], row?.tiles?.[x]]
        .find((id): id is number => typeof id === "number" && id >= 0);
      if (tile === undefined || touched.has(tile)) continue;
      if (shared.has(tile)) {
        skippedShared += 1;
        continue;
      }
      touched.add(tile);
      setPassageMark(tileset, tile, ch === "*" ? "star" : ch === "." ? "o" : "x");
      updatedTiles += 1;
    }
  }
  return { updatedTiles, skippedShared };
}

const PART_KIND_KO: Readonly<Record<StructureKitPartKind, string>> = {
  entrance: "입구 문",
  interact: "조사",
  keeper: "점원",
  seat: "좌석",
  board: "탑승",
  sign: "간판",
  anchor: "기준점",
  window: "창문",
};

/** 도장/배치 도구 요약문 뒤에 붙이는 한 줄 의미 좌표 안내(입구 문 외 상호작용·점원·좌석·탑승 부위). */
export function formatNonEntrancePartsNote(parts: readonly ResolvedKitPart[]): string {
  const useful = parts.filter((p) => p.kind !== "entrance" && p.kind !== "window");
  if (useful.length === 0) return "";
  const items = useful.map((p) => {
    const span = p.width > 1 || p.height > 1 ? ` ${p.width}×${p.height}` : "";
    const front = p.front ? ` [접근 (${p.front.x},${p.front.y})]` : "";
    return `${PART_KIND_KO[p.kind]} (${p.x},${p.y})${span}${front}`;
  });
  return ` · 주요 위치 ${items.join(", ")}`;
}

/** 킷 부위 정의 유효성 검사(경계 내 좌표 여부). */
export function validateKitParts(
  kit: Pick<SectionStructureKitDef, "width" | "height">,
  parts: readonly StructureKitPart[],
): string[] {
  const errors: string[] = [];
  for (const p of parts) {
    if (p.dx < 0 || p.dy < 0 || p.w < 1 || p.h < 1 || p.dx + p.w > kit.width || p.dy + p.h > kit.height) {
      errors.push(`part "${p.id}" (${p.kind}) rect (${p.dx},${p.dy} ${p.w}x${p.h}) out of ${kit.width}x${kit.height}`);
    }
  }
  return errors;
}
