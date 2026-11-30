// i18n/domTranslator.ts
// 편집기 DOM 의 한국어 글자를 선택한 언어로 바꿔 보여 준다.
//
// 왜 DOM 계층인가: 한국어 UI 문자열이 1,100여 파일에 약 1만 4천 개 인라인으로 박혀 있다.
// 호출부마다 t() 로 감싸는 전환은 한 PR 로 끝낼 수 없고, 그동안 새 코드가 계속 한국어를 넣는다.
// 그래서 **원문은 그대로 두고** 렌더된 텍스트 노드와 속성(title·aria-label·placeholder·alt)을
// 카탈로그로 바꾼다. 카탈로그에 없는 글자(사용자 저작 콘텐츠·AI 답변)는 절대 건드리지 않는다.
//
// 원문 보존: 바꾼 노드마다 원문과 표시값을 기억한다. 언어를 다시 고르면 원문에서 다시 번역하고,
// 앱이 노드 글자를 새로 쓰면(표시값과 달라지면) 그 새 글자를 원문으로 삼는다.
//
// 번역하지 않는 곳: 게임 화면(.player-layout — 저자가 출하하는 게임의 글자라 편집기 언어를 따르면 안 된다),
// 입력 영역(textarea·contenteditable), 코드 블록, `translate="no"` / `.notranslate` / `[data-i18n-skip]`.

import { containsHangul, type Translator } from "@/i18n/translator";

const TRANSLATED_ATTRIBUTES = ["title", "aria-label", "placeholder", "alt"] as const;
// 속성까지 통째로 건너뛰는 영역.
const SKIP_SELECTOR = ["script", "style", "[translate='no']", ".notranslate", "[data-i18n-skip]", ".player-layout"].join(",");
// 저자 글자로 표시한 자리. 번들 기본 데이터 이름(`@data` 카탈로그 키)과 원문 전체가 같을 때만 바꾼다.
const AUTHORED_SELECTOR = ["[translate='no']", ".notranslate"].join(",");
// 기본 데이터 이름도 바꾸지 않는 자리 — 게임 화면·스크립트·명시적 건너뛰기.
const NEVER_SELECTOR = ["script", "style", "[data-i18n-skip]", ".player-layout"].join(",");
// 안의 글자(사용자 입력)만 건너뛰고, placeholder·title 같은 자기 속성은 번역하는 요소.
const TEXT_ONLY_SKIP_SELECTOR = ["textarea", "code", "pre", "[contenteditable='true']", "[contenteditable='']"].join(",");

type Shown = { source: string; shown: string; gen: number; scoped: boolean; dataOnly: boolean };

const textState = new WeakMap<Text, Shown>();
const attrState = new WeakMap<Element, Map<string, Shown>>();
const TRANSLATION_CACHE_LIMIT = 4096;
let nextPassGeneration = 1;

// 앱 코드가 화면 글자를 다시 읽어 한국어 원문과 비교하는 곳(상태 문구·확대 단추 등)은
// textContent 대신 이 두 함수를 쓴다. 번역 계층이 없거나 아직 안 바꾼 노드면 화면 값 그대로다.
export function sourceTextOf(node: Node | null | undefined): string {
  if (!node) return "";
  if (node.nodeType === Node.TEXT_NODE) {
    const text = node as Text;
    const state = textState.get(text);
    return state && state.shown === text.data ? state.source : text.data;
  }
  let out = "";
  node.childNodes.forEach((child) => {
    if (child.nodeType === Node.TEXT_NODE || child.nodeType === Node.ELEMENT_NODE) out += sourceTextOf(child);
  });
  return out;
}

export function sourceAttributeOf(element: Element, name: string): string | null {
  const current = element.getAttribute(name);
  if (current === null) return null;
  const state = attrState.get(element)?.get(name);
  return state && state.shown === current ? state.source : current;
}

export type DomTranslator = {
  retranslate(translator: Translator | null): void;
  stop(): void;
};

export function installDomTranslator(root: Node, initial: Translator | null): DomTranslator {
  let translator = initial;
  let generation = nextPassGeneration++;
  const cache = new Map<string, string | null>();

  const lookup = (source: string): string | null => {
    if (!translator) return null;
    const hit = cache.get(source);
    if (hit !== undefined) return hit;
    const core = source.trim();
    const translated = translator.translate(core);
    const result = translated === null ? null : source.slice(0, source.indexOf(core)) + translated + source.slice(source.indexOf(core) + core.length);
    if (cache.size >= TRANSLATION_CACHE_LIMIT) cache.clear();
    cache.set(source, result);
    return result;
  };

  const skipped = (element: Element | null): boolean => element !== null && element.closest(SKIP_SELECTOR) !== null;
  const textSkipped = (element: Element | null): boolean =>
    element !== null && (element.closest(SKIP_SELECTOR) !== null || element.closest(TEXT_ONLY_SKIP_SELECTOR) !== null);
  const dataNameOnly = (element: Element | null): boolean =>
    element !== null &&
    element.closest(AUTHORED_SELECTOR) !== null &&
    element.closest(NEVER_SELECTOR) === null &&
    element.closest(TEXT_ONLY_SKIP_SELECTOR) === null;
  const lookupDataName = (source: string): string | null => {
    const core = source.trim();
    const hit = translator?.dataName(core) ?? null;
    if (hit === null) return null;
    const at = source.indexOf(core);
    return source.slice(0, at) + hit + source.slice(at + core.length);
  };

  // 자리마다 뜻이 다른 원문(`@scope(...)` 카탈로그 키)은 그 자리의 번역을 먼저 쓴다.
  const lookupAt = (source: string, element: Element | null): string | null => {
    const scoped = translator?.scoped(source.trim()) ?? [];
    const hit = element ? scoped.find((entry) => element.closest(entry.selector) !== null) : undefined;
    if (!hit) return lookup(source);
    const core = source.trim();
    const at = source.indexOf(core);
    return source.slice(0, at) + hit.target + source.slice(at + core.length);
  };

  const translateText = (node: Text, knownMode?: "normal" | "dataOnly"): void => {
    const current = node.data;
    const state = textState.get(node);
    const dataOnly = knownMode !== undefined ? knownMode === "dataOnly" : dataNameOnly(node.parentElement);
    if (state && state.shown === current && state.gen === generation && !state.scoped && state.dataOnly === dataOnly) return;
    if (!translator && !state) return;
    const source = state && state.shown === current ? state.source : current;
    if (!containsHangul(source)) {
      if (state) textState.delete(node);
      return;
    }
    if (knownMode === undefined && !dataOnly && textSkipped(node.parentElement)) return;
    const hasScoped = !dataOnly && (translator?.scoped(source.trim()).length ?? 0) > 0;
    const next = (dataOnly ? lookupDataName(source) : lookupAt(source, node.parentElement)) ?? source;
    if (next !== current) node.data = next;
    textState.set(node, { source, shown: next, gen: generation, scoped: hasScoped, dataOnly });
  };

  const translateAttributes = (element: Element, knownMode?: "normal" | "dataOnly"): void => {
    if (!element.hasAttributes()) return;
    let resolvedDataOnly: boolean | undefined = knownMode !== undefined ? knownMode === "dataOnly" : undefined;
    for (const name of TRANSLATED_ATTRIBUTES) {
      const current = element.getAttribute(name);
      if (current === null) continue;
      const states = attrState.get(element);
      const state = states?.get(name);
      if (state && state.shown === current && state.gen === generation && !state.scoped) {
        if (resolvedDataOnly === undefined) {
          resolvedDataOnly = dataNameOnly(element);
          if (!resolvedDataOnly && skipped(element)) return;
        }
        if (state.dataOnly === resolvedDataOnly) continue;
      }
      if (!translator && !state) continue;
      const source = state && state.shown === current ? state.source : current;
      if (!containsHangul(source)) continue;
      if (resolvedDataOnly === undefined) {
        resolvedDataOnly = dataNameOnly(element);
        if (!resolvedDataOnly && skipped(element)) return;
      }
      const hasScoped = !resolvedDataOnly && (translator?.scoped(source.trim()).length ?? 0) > 0;
      const next = (resolvedDataOnly ? lookupDataName(source) : lookupAt(source, element)) ?? source;
      if (next !== current) element.setAttribute(name, next);
      const map = states ?? new Map<string, Shown>();
      map.set(name, { source, shown: next, gen: generation, scoped: hasScoped, dataOnly: resolvedDataOnly });
      if (!states) attrState.set(element, map);
    }
  };

  // 저자 글자 자리 안: 하향 탐색에서 NEVER/TEXT_ONLY_SKIP 하위만 거부하고 기본 데이터 이름만 바꾼다.
  const translateDataNames = (start: Element): void => {
    translateAttributes(start, "dataOnly");
    const walker = document.createTreeWalker(start, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {
      acceptNode: (node) => {
        if (node.nodeType !== Node.ELEMENT_NODE) return NodeFilter.FILTER_ACCEPT;
        const element = node as Element;
        if (element.matches(NEVER_SELECTOR) || element.matches(TEXT_ONLY_SKIP_SELECTOR)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      },
    });
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      if (node.nodeType === Node.TEXT_NODE) translateText(node as Text, "dataOnly");
      else translateAttributes(node as Element, "dataOnly");
    }
  };

  const translateTree = (start: Node): void => {
    if (start.nodeType === Node.TEXT_NODE) {
      translateText(start as Text);
      return;
    }
    if (start.nodeType !== Node.ELEMENT_NODE && start.nodeType !== Node.DOCUMENT_NODE && start.nodeType !== Node.DOCUMENT_FRAGMENT_NODE) return;
    if (start.nodeType === Node.ELEMENT_NODE) {
      const startEl = start as Element;
      if (skipped(startEl)) {
        if (dataNameOnly(startEl)) translateDataNames(startEl);
        return;
      }
      translateAttributes(startEl, "normal");
      if (startEl.closest(TEXT_ONLY_SKIP_SELECTOR)) return;
    }
    const walker = document.createTreeWalker(start, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {
      acceptNode: (node) => {
        if (node.nodeType !== Node.ELEMENT_NODE) return NodeFilter.FILTER_ACCEPT;
        const element = node as Element;
        if (element.matches(SKIP_SELECTOR)) {
          if (element.matches(AUTHORED_SELECTOR) && !element.matches(NEVER_SELECTOR) && !element.matches(TEXT_ONLY_SKIP_SELECTOR)) {
            translateDataNames(element);
          }
          return NodeFilter.FILTER_REJECT;
        }
        if (element.matches(TEXT_ONLY_SKIP_SELECTOR)) {
          translateAttributes(element, "normal");
          return NodeFilter.FILTER_REJECT;
        }
        return NodeFilter.FILTER_ACCEPT;
      },
    });
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      if (node.nodeType === Node.TEXT_NODE) translateText(node as Text, "normal");
      else translateAttributes(node as Element, "normal");
    }
  };

  const observer = new MutationObserver((records) => {
    const addedRoots = new Set<Node>();
    const dirtyTexts = new Set<Text>();
    const dirtyAttrs = new Set<Element>();
    for (const record of records) {
      if (record.type === "childList") {
        record.addedNodes.forEach((node) => {
          if (root.contains(node)) addedRoots.add(node);
        });
      } else if (record.type === "characterData") {
        if (root.contains(record.target)) dirtyTexts.add(record.target as Text);
      } else if (record.type === "attributes") {
        if (root.contains(record.target)) dirtyAttrs.add(record.target as Element);
      }
    }
    if (addedRoots.size > 1) {
      for (const node of [...addedRoots]) {
        let parent = node.parentNode;
        while (parent) {
          if (addedRoots.has(parent)) {
            addedRoots.delete(node);
            break;
          }
          parent = parent.parentNode;
        }
      }
    }
    for (const node of addedRoots) translateTree(node);
    for (const text of dirtyTexts) translateText(text);
    for (const element of dirtyAttrs) translateAttributes(element);
    // 자신이 바꾼 node.data / setAttribute 로 인한 자기 반향(double-pass) MutationObserver 콜백을 비운다.
    observer.takeRecords();
  });

  translateTree(root);
  observer.observe(root, {
    subtree: true,
    childList: true,
    characterData: true,
    attributes: true,
    attributeFilter: [...TRANSLATED_ATTRIBUTES],
  });

  return {
    retranslate(next: Translator | null): void {
      translator = next;
      generation = nextPassGeneration++;
      cache.clear();
      translateTree(root);
      observer.takeRecords();
    },
    stop(): void {
      observer.disconnect();
    },
  };
}
