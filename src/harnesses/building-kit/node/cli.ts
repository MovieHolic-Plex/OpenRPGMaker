/**
 * 레거시 호환 별칭 입구 (`building-kit` → `building-gen`).
 * `npm run harness -- building-kit <단계>` 는 레지스트리 별칭으로도 `building-gen` 으로 연결되지만,
 * 이 파일을 직접 불러오는 경로도 동일하게 `building-gen/node/cli.ts` 로 위임한다.
 */
export { run } from "../../building-gen/node/cli";
