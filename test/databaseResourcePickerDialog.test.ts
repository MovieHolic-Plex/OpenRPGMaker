import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const colorKeyRequests: string[] = [];
vi.mock("@/assets/transparentColorKeyBackground", () => ({
  transparentColorKeyDataUrl: async (path: string) => {
    colorKeyRequests.push(path);
    return "data:image/png;base64,KEYED";
  },
}));

import { AUTHORABLE_FACESET_FACE_ASSETS, GENERATED_FACESET_FACE_IDS, LEGACY_FACESET_SHEET_IDS } from "@/assets/facesetFaceAssets";
import {
  listDatabaseResourceOptionsForTest,
  openDatabaseResourcePickerDialog,
  resourcePickerControl,
} from "@/editor/panels/databaseResourcePickerDialog";
import { createBlankProject } from "@/project/defaults";
import { store } from "@/project/store";
import { findByTestId, installFakeDom, FakeElement, type FakeNode } from "./fakeDom";

let restoreDom: (() => void) | undefined;

beforeEach(() => {
  colorKeyRequests.length = 0;
  restoreDom = installFakeDom();
});

afterEach(() => {
  restoreDom?.();
  restoreDom = undefined;
});

describe("database resource picker catalog", () => {
  it("lists icon and monster candidates from bundled assets", () => {
    const project = createBlankProject();
    const icons = listDatabaseResourceOptionsForTest("icon", project);
    const monsters = listDatabaseResourceOptionsForTest("monster", project);
    const titles = listDatabaseResourceOptionsForTest("title", project);

    expect(icons.some((entry) => entry.id.startsWith("cc0-jetrel-"))).toBe(true);
    expect(monsters.some((entry) => entry.id.includes("enemy") || entry.id.includes("monster"))).toBe(true);
    expect(titles.length).toBeGreaterThan(0);
  });

  it("reuses the faceset catalog until uploaded resources change", () => {
    const project = createBlankProject();
    const first = listDatabaseResourceOptionsForTest("faceset", project);
    expect(listDatabaseResourceOptionsForTest("faceset", project)).toBe(first);
    project.assets.uploaded.face_extra = { id: "face_extra", name: "추가 얼굴", kind: "faceset", dataUrl: "data:image/png;base64,AA==", meta: {} };
    expect(listDatabaseResourceOptionsForTest("faceset", project)).not.toBe(first);
    expect(listDatabaseResourceOptionsForTest("faceset", project).some((entry) => entry.id === "face_extra")).toBe(true);
  });

  it("lists facesets and charsets for actor sheet picking", () => {
    const project = createBlankProject();
    const faces = listDatabaseResourceOptionsForTest("faceset", project);
    const charsets = listDatabaseResourceOptionsForTest("charset", project);
    expect(faces.some((entry) => entry.id.includes("faceset"))).toBe(true);
    expect(charsets.some((entry) => entry.id.includes("charset"))).toBe(true);
  });

  // 얼굴 한 칸 = 파일 한 장. 피커는 저작 가능한 낱장만 나열하고, 분할 전 시트 id 와
  // 생성 시리즈(hero-XX-face) 낱장은 목록에서 빠진다.
  it("lists one option per standalone face file and drops the legacy sheets", () => {
    const project = createBlankProject();
    const faces = listDatabaseResourceOptionsForTest("faceset", project);
    const ids = faces.map((entry) => entry.id);
    for (const asset of AUTHORABLE_FACESET_FACE_ASSETS) expect(ids).toContain(asset.id);
    for (const sheetId of LEGACY_FACESET_SHEET_IDS) expect(ids).not.toContain(sheetId);
    for (const generatedId of GENERATED_FACESET_FACE_IDS) expect(ids).not.toContain(generatedId);
  });
});

describe("faceset picker dialog", () => {
  it("renders per-face options and no face-index control", () => {
    store.replace(createBlankProject());
    openDatabaseResourcePickerDialog({
      kind: "faceset",
      title: "얼굴 고르기",
      currentId: "easyrpg-faceset-actor1-07",
      testidPrefix: "face-pick",
      onConfirm: () => {},
    });
    const body = document.body as unknown as FakeNode;
    expect(findByTestId(body, "face-pick")).not.toBeNull();
    expect(findByTestId(body, "face-pick-option-easyrpg-faceset-actor1-07")).not.toBeNull();
    // 얼굴 격자는 고정 칸으로 창만 그린다. 첫 화면 밖의 얼굴은 스크롤 전에 DOM 에 없다.
    expect(findByTestId(body, "face-pick-option-easyrpg-faceset-people1-15")).toBeNull();
    const rendered = findByTestId(body, "face-pick-list")?.querySelectorAll("button").length ?? 0;
    expect(rendered).toBeGreaterThan(0);
    expect(rendered).toBeLessThan(listDatabaseResourceOptionsForTest("faceset", store.getCurrent()).length);
    expect(findByTestId(body, "face-pick-option-easyrpg-faceset-actor1")).toBeNull();
    expect(findByTestId(body, "face-pick-face-index")).toBeNull();
  });

  // 캐릭셋 원본(RTP·업로드 모두)은 배경이 단색이고 알파가 없다. 키아웃하지 않으면
  // 캐릭터 그래픽을 고르는 목록 전체가 스프라이트 뒤에 청록 사각형을 달고 나온다.
  it("swaps charset thumbnails to a color-keyed image", async () => {
    store.replace(createBlankProject());
    const row = resourcePickerControl({
      label: "캐릭터셋",
      resourceId: "easyrpg-charset-actor1",
      kind: "charset",
      testid: "charset-key",
      onChange: () => {},
      rerender: () => {},
    }) as unknown as FakeNode;

    const crop = (row as unknown as FakeElement).querySelector(".db-resource-picker-crop");
    expect(crop).not.toBeNull();
    expect(colorKeyRequests).toHaveLength(1);
    await Promise.resolve();
    await Promise.resolve();
    expect(crop?.style.getPropertyValue("--db-resource-url")).toBe('url("data:image/png;base64,KEYED")');
  });

  it("confirms the picked face id alone", () => {
    store.replace(createBlankProject());
    const picked: string[] = [];
    openDatabaseResourcePickerDialog({
      kind: "faceset",
      title: "얼굴 고르기",
      currentId: "easyrpg-faceset-actor1-00",
      testidPrefix: "face-pick",
      onConfirm: (result) => {
        picked.push(result.resourceId);
        expect(Object.keys(result)).not.toContain("faceIndex");
      },
    });
    const body = document.body as unknown as FakeNode;
    findByTestId(body, "face-pick-option-easyrpg-faceset-actor2-03")?.dispatchEvent(new Event("click"));
    findByTestId(body, "face-pick-ok")?.dispatchEvent(new Event("click"));
    expect(picked).toEqual(["easyrpg-faceset-actor2-03"]);
  });
});
