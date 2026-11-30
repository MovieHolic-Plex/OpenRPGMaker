import type { SmallTaskScope } from "@/ai/smallTaskScope";
import { newCommand } from "@/editor/eventCommandFactory";
import type { JsonSchema } from "@/editor/tools/types";
import {
  EventCommandEditError,
  eventCommandHash,
  insertEventCommand,
  updateEventCommand,
} from "@/project/eventCommands/singleCommandOps";
import { validateCommandArray } from "@/project/io/shapeCommandFields";
import type { Command } from "@/project/types";
import { commandListAt, eventName, koreanSentence, scopedPage, updateScopedPage } from "./core/helpers";
import { PrimitiveError, STALE_COMMAND_LIST } from "./errors";
import type { PrimitiveContext, SmallTaskPrimitive } from "./types";

type ExpansionV3Kind =
  | "inspectHotspot"
  | "combinationLock"
  | "characterLeap"
  | "throwProjectile"
  | "toastNotification"
  | "bossIntroCard"
  | "radialChoiceWheel"
  | "scrollingText"
  | "visionCone"
  | "crisisCountdown";

type Spec = {
  readonly unit: string;
  readonly title: string;
  readonly fields: Record<string, JsonSchema>;
  readonly requiredOnInsert?: readonly string[];
};

const strField = (description: string): JsonSchema => ({ type: "string", description });
const numField = (description: string, minimum?: number, maximum?: number): JsonSchema => ({
  type: "integer",
  ...(minimum !== undefined ? { minimum } : {}),
  ...(maximum !== undefined ? { maximum } : {}),
  description,
});
const boolField = (description: string): JsonSchema => ({ type: "boolean", description });
const enumField = (description: string, values: readonly string[]): JsonSchema => ({
  type: "string",
  enum: [...values],
  description,
});

const SPECS: Record<ExpansionV3Kind, Spec> = {
  inspectHotspot: {
    unit: "01-cmd-dialogue",
    title: "장면 포인트 조사",
    fields: {
      title: strField("조사 화면 상단 제목."),
      subtitle: strField("하단 안내 문구."),
      hotspots: {
        type: "array",
        minItems: 1,
        description: "클릭 가능한 조사 지점 배열.",
        items: {
          type: "object",
          properties: {
            label: strField("조사 지점 이름."),
            x: numField("가로 좌표(0~100%).", 0, 100),
            y: numField("세로 좌표(0~100%).", 0, 100),
            clueText: strField("클릭 시 표시할 단서 문구."),
            switchId: strField("조사 시 켤 스위치 식별자."),
          },
          required: ["label", "x", "y", "clueText"],
        },
      },
      allowCancel: boolField("중도 닫기 허용 여부."),
      completedSwitchId: strField("모두 조사 완료 시 켤 스위치 식별자."),
    },
    requiredOnInsert: ["title"],
  },
  combinationLock: {
    unit: "01-cmd-dialogue",
    title: "다이얼 · 자물쇠 퍼즐",
    fields: {
      prompt: strField("자물쇠 안내 문구."),
      mode: enumField("자물쇠 다이얼 종류.", ["digits", "runes", "gems"]),
      answer: strField("정답 조합 문자열(2~6칸)."),
      allowCancel: boolField("취소 허용 여부."),
      successSwitchId: strField("해제 성공 시 켤 스위치 식별자."),
    },
    requiredOnInsert: ["answer"],
  },
  characterLeap: {
    unit: "09-cmd-move-system",
    title: "점프 · 포물선 도약",
    fields: {
      dx: numField("가로 이동 칸 수(-12~12).", -12, 12),
      dy: numField("세로 이동 칸 수(-12~12).", -12, 12),
      heightPx: numField("포물선 도약 높이(4~64px).", 4, 64),
      durationMs: numField("도약 시간(120~2400ms).", 120, 2400),
      passabilityCheck: boolField("착지 지점 충돌 검사 여부."),
      dustEffect: boolField("착지 먼지 연출 여부."),
      wait: boolField("착지까지 대기 여부."),
    },
  },
  throwProjectile: {
    unit: "09-cmd-move-system",
    title: "투사체 · 원거리 투척",
    fields: {
      style: enumField("투사체 외형.", ["arrow", "stone", "fireball", "magic", "gift"]),
      arcHeightPx: numField("곡사 높이(0~64px).", 0, 64),
      durationMs: numField("비행 시간(120~3000ms).", 120, 3000),
      hitSwitchId: strField("명중 시 켤 스위치 식별자."),
      wait: boolField("착탄까지 대기 여부."),
    },
  },
  toastNotification: {
    unit: "01-cmd-dialogue",
    title: "획득 · 알림 토스트",
    fields: {
      title: strField("토스트 알림 제목."),
      subtitle: strField("보조 설명 문구."),
      tone: enumField("토스트 성격.", ["item", "gold", "quest", "unlock", "warning"]),
      durationMs: numField("표시 시간(600~8000ms).", 600, 8000),
      grantItemId: strField("동시 지급할 아이템 식별자."),
      grantCount: numField("지급 아이템 개수.", 1, 99),
      grantGold: numField("동시 지급할 골드.", 0, 999999),
      wait: boolField("사라질 때까지 대기 여부."),
    },
    requiredOnInsert: ["title"],
  },
  bossIntroCard: {
    unit: "07-cmd-staging",
    title: "보스 · 강적 등장 컷인",
    fields: {
      epithet: strField("상단 칭호·이명."),
      title: strField("보스·강적 본명."),
      subtitle: strField("하단 부제."),
      theme: enumField("컷인 테마.", ["boss", "rival", "mystery", "duel"]),
      durationMs: numField("표시 시간(800~8000ms).", 800, 8000),
      wait: boolField("연출 완료까지 대기 여부."),
    },
    requiredOnInsert: ["title"],
  },
  radialChoiceWheel: {
    unit: "01-cmd-dialogue",
    title: "4방향 행동 선택 휠",
    fields: {
      prompt: strField("상단 안내 문구."),
      upLabel: strField("위쪽(▲=1) 선택지."),
      rightLabel: strField("오른쪽(▶=2) 선택지."),
      downLabel: strField("아래쪽(▼=3) 선택지."),
      leftLabel: strField("왼쪽(◀=4) 선택지."),
      variableId: strField("선택 결과를 저장할 변수 식별자."),
      allowCancel: boolField("취소 허용 여부(취소 시 0)."),
    },
    requiredOnInsert: ["upLabel", "rightLabel", "variableId"],
  },
  scrollingText: {
    unit: "07-cmd-staging",
    title: "서사 · 스태프롤 스크롤",
    fields: {
      heading: strField("상단 머리말 제목."),
      body: strField("위로 흘러갈 서사 또는 크레딧 본문."),
      backdrop: enumField("배경 어둡기.", ["dim", "black", "transparent"]),
      speedPxPerSec: numField("스크롤 속도(12~140px/s).", 12, 140),
      skippable: boolField("건너뛰기 허용 여부."),
    },
    requiredOnInsert: ["body"],
  },
  visionCone: {
    unit: "09-cmd-move-system",
    title: "경비 시야각 콘 표시",
    fields: {
      targetEventId: strField("시야를 켤 경비 이벤트 식별자(비우면 이 이벤트)."),
      mode: enumField("시야 켜기(enable) 또는 해제(disable).", ["enable", "disable"]),
      rangeTiles: numField("감지 거리(1~8칸).", 1, 8),
      angleDeg: numField("시야각(25~150도).", 25, 150),
      color: enumField("시야 색상.", ["amber", "red", "cyan"]),
      detectedSwitchId: strField("주인공 진입 발각 시 켤 스위치 식별자."),
    },
  },
  crisisCountdown: {
    unit: "07-cmd-staging",
    title: "위기 탈출 카운트다운",
    fields: {
      mode: enumField("카운트다운 시작(start) 또는 정지(stop).", ["start", "stop"]),
      label: strField("상단 위기 경고 문구."),
      durationSec: numField("제한 시간(3~600초).", 3, 600),
      style: enumField("위기 테마.", ["danger", "arcane", "stealth"]),
      expireSwitchId: strField("시간 만료 시 켤 스위치 식별자."),
    },
  },
};

const indexSchema: JsonSchema = { type: "integer", minimum: 0, description: "명령 목록 안의 위치. 첫 줄은 0." };
const branchPathSchema: JsonSchema = { type: "array", items: { type: "integer" }, description: "분기 경로. 최상위 목록이면 생략." };
const expectedHashSchema: JsonSchema = { type: "string", minLength: 1, description: "현재 명령 줄 해시." };

function scope(ctx: PrimitiveContext): SmallTaskScope {
  const { map, event, page } = scopedPage(ctx);
  return { kind: "eventPage", mapId: map.id, eventId: event.id, pageId: page.id };
}

function mergeCommand(base: Command, spec: Spec, args: Record<string, unknown>): Command {
  const patch: Record<string, unknown> = {};
  for (const key of Object.keys(spec.fields)) {
    if (args[key] !== undefined) patch[key] = args[key];
  }
  const candidate = { ...base, ...patch } as Command;
  validateCommandArray("commands", [candidate]);
  return candidate;
}

function makePair(kind: ExpansionV3Kind): readonly SmallTaskPrimitive[] {
  const spec = SPECS[kind];
  return [
    {
      id: `cmd.${kind}.insert`,
      unit: spec.unit,
      title: `${spec.title} 추가`,
      covers: { commandKinds: [kind] },
      targets: ["event"],
      args: {
        type: "object",
        properties: { index: indexSchema, branchPath: branchPathSchema, ...spec.fields },
        ...(spec.requiredOnInsert ? { required: [...spec.requiredOnInsert] } : {}),
        additionalProperties: false,
      },
      scope,
      describe(ctx) {
        return koreanSentence(`『${eventName(scopedPage(ctx).event)}』에 ${spec.title} 명령을 넣었어요.`);
      },
      apply(ctx, args) {
        const branchPath = (args.branchPath as number[] | undefined) ?? [];
        return updateScopedPage(ctx, (page) => {
          const list = commandListAt(page, branchPath);
          const idx = typeof args.index === "number" ? args.index : list.length;
          if (!Number.isSafeInteger(idx) || idx < 0 || idx > list.length) {
            throw new PrimitiveError("범위 밖: 명령을 넣을 위치를 찾을 수 없어요.");
          }
          const cmd = mergeCommand(newCommand(kind), spec, args);
          try {
            return insertEventCommand(page, [...branchPath, idx], cmd);
          } catch (err) {
            if (err instanceof EventCommandEditError) throw new PrimitiveError(STALE_COMMAND_LIST);
            throw err;
          }
        });
      },
    },
    {
      id: `cmd.${kind}.update`,
      unit: spec.unit,
      title: `${spec.title} 수정`,
      covers: { commandKinds: [kind] },
      targets: ["event"],
      args: {
        type: "object",
        properties: { index: indexSchema, branchPath: branchPathSchema, expectedHash: expectedHashSchema, ...spec.fields },
        required: ["index", "expectedHash"],
        additionalProperties: false,
      },
      scope,
      describe(ctx) {
        return koreanSentence(`『${eventName(scopedPage(ctx).event)}』의 ${spec.title} 명령을 고쳤어요.`);
      },
      apply(ctx, args) {
        const branchPath = (args.branchPath as number[] | undefined) ?? [];
        const idx = args.index as number;
        const expectedHash = args.expectedHash as string;
        return updateScopedPage(ctx, (page) => {
          const list = commandListAt(page, branchPath);
          const current = list[idx];
          if (!current || current.kind !== kind || eventCommandHash(current) !== expectedHash) {
            throw new PrimitiveError(STALE_COMMAND_LIST);
          }
          const next = mergeCommand(current, spec, args);
          try {
            return updateEventCommand(page, [...branchPath, idx], next as unknown as Readonly<Record<string, unknown>>, expectedHash);
          } catch (err) {
            if (err instanceof EventCommandEditError) throw new PrimitiveError(STALE_COMMAND_LIST);
            throw err;
          }
        });
      },
    },
  ];
}

export const EXPANSION_V3_PRIMITIVES: readonly SmallTaskPrimitive[] = (Object.keys(SPECS) as ExpansionV3Kind[]).flatMap(makePair);
