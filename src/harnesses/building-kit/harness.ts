/**
 * 레거시 호환 별칭 — `building-kit` 은 `building-gen` 하네스로 통합되었다.
 * 정본 정의: `src/harnesses/building-gen/harness.ts`.
 * `npm run harness -- building-kit <단계>` 역시 레지스트리 alias 를 통해 `building-gen` CLI 로 연결된다.
 */
export { BUILDING_GEN_HARNESS as BUILDING_KIT_HARNESS } from "../building-gen/harness";
