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

type ExpansionKind =
  | "setStringVariable"
  | "inputText"
  | "readDocument"
  | "actionGauge"
  | "locationBanner"
  | "speechBubble"
  | "pushPullObject"
  | "impactFrame";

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

const SPECS: Record<ExpansionKind, Spec> = {
  setStringVariable: {
    unit: "03-cmd-switch-var",
    title: "문자열 변수 조작",
    fields: {
      stringVariableId: strField("조작할 문자열 변수 식별자."),
      op: enumField("대입(=), 이어붙이기(+=), 비우기(clear).", ["=", "+=", "clear"]),
      value: strField("저장하거나 이어붙일 문자열 값."),
    },
    requiredOnInsert: ["stringVariableId"],
  },
  inputText: {
    unit: "01-cmd-dialogue",
    title: "암호 · 문자열 입력",
    fields: {
      stringVariableId: strField("입력값을 저장할 문자열 변수 식별자."),
      prompt: strField("안내 질문 문구."),
      placeholder: strField("입력칸 힌트 문구."),
      defaultValue: strField("초기 입력값."),
      maxLength: numField("최대 글자 수(1~64).", 1, 64),
      allowCancel: boolField("취소 허용 여부."),
      cancelSwitchId: strField("취소 여부를 기록할 스위치 식별자."),
    },
    requiredOnInsert: ["stringVariableId"],
  },
  readDocument: {
    unit: "01-cmd-dialogue",
    title: "문서 · 쪽지 열람",
    fields: {
      title: strField("문서 제목."),
      subtitle: strField("문서 부제 또는 출처."),
      style: enumField("문서 양식.", ["parchment", "letter", "stone", "terminal"]),
      pages: { type: "array", items: { type: "string" }, minItems: 1, description: "문서 각 페이지 본문 배열." },
    },
    requiredOnInsert: ["title", "pages"],
  },
  actionGauge: {
    unit: "01-cmd-dialogue",
    title: "시전 · 채집 게이지",
    fields: {
      label: strField("게이지 위에 표시할 행동 문구."),
      durationMs: numField("소요 시간(밀리초, 300~15000).", 300, 15000),
      style: enumField("게이지 종류.", ["gather", "cast", "unlock", "pray"]),
      allowCancel: boolField("Esc 취소 허용 여부."),
      resultSwitchId: strField("완료 결과를 기록할 스위치 식별자."),
    },
    requiredOnInsert: ["label"],
  },
  locationBanner: {
    unit: "07-cmd-staging",
    title: "장소 · 챕터 배너",
    fields: {
      title: strField("배너 본제목."),
      eyebrow: strField("장 번호 또는 머리말."),
      subtitle: strField("배너 부제."),
      theme: enumField("배너 테마.", ["classic", "cinematic", "minimal"]),
      durationMs: numField("표시 시간(밀리초, 600~10000).", 600, 10000),
      wait: boolField("사라질 때까지 대기 여부."),
    },
    requiredOnInsert: ["title"],
  },
  speechBubble: {
    unit: "01-cmd-dialogue",
    title: "필드 말풍선 대사",
    fields: {
      text: strField("말풍선 대사 문구."),
      mood: enumField("말투 종류.", ["normal", "shout", "whisper", "thought"]),
      durationMs: numField("표시 시간(밀리초, 400~10000).", 400, 10000),
      wait: boolField("사라질 때까지 대기 여부."),
    },
    requiredOnInsert: ["text"],
  },
  pushPullObject: {
    unit: "09-cmd-move-system",
    title: "오브젝트 밀기 · 당기기",
    fields: {
      targetEventId: strField("밀거나 당길 이벤트 식별자(비우면 이 이벤트)."),
      mode: enumField("밀기(push) 또는 당기기(pull).", ["push", "pull"]),
      direction: enumField("이동 방향.", ["fromPlayer", "up", "right", "down", "left"]),
      steps: numField("이동 칸 수(1~8).", 1, 8),
      speed: numField("이동 속도(1~6).", 1, 6),
      passabilityCheck: boolField("벽·이벤트 충돌 검사 여부."),
      successSwitchId: strField("이동 성공 여부 기록 스위치 식별자."),
      goalX: numField("목표 X 좌표."),
      goalY: numField("목표 Y 좌표."),
      goalSwitchId: strField("목표 도착 시 켤 스위치 식별자."),
      wait: boolField("완료까지 대기 여부."),
    },
  },
  impactFrame: {
    unit: "07-cmd-staging",
    title: "타격 정지 · 임팩트 연출",
    fields: {
      preset: enumField("임팩트 프리셋.", ["hit", "roar", "collapse", "lightning"]),
      hitstopMs: numField("히트스톱 정지 시간(밀리초, 0~600).", 0, 600),
      flashColor: enumField("플래시 색상.", ["white", "red", "yellow", "black", "none"]),
      shakeIntensity: numField("진동 세기(0~12).", 0, 12),
      durationMs: numField("지속 시간(밀리초, 100~3000).", 100, 3000),
      wait: boolField("완료까지 대기 여부."),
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

function makePair(kind: ExpansionKind): readonly SmallTaskPrimitive[] {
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

export const EXPANSION_PRIMITIVES: readonly SmallTaskPrimitive[] = (Object.keys(SPECS) as ExpansionKind[]).flatMap(makePair);
