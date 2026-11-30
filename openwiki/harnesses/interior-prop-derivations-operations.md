# 기물 파생 — 실행·점검·복구·이관

설계와 한계는 [기물 파생 정본](interior-prop-derivations.md)을 먼저 읽는다.
아래 쓰기 명령은 운영자가 필요하다고 판단한 때만 실행한다.

## 1. 실제 대상을 먼저 확인한다

| 항목 | 운영 확인 위치 / 환경변수 |
|---|---|
| 통합 입구 / 기물 단독 / 공간 단독 | `http://mdc-server:18315/harness` · `/harness/props` · `/spaces` |
| 통합 유닛 | `super-harness.service` (18312는 같은 프로세스의 HTTP 307 이동 전용) |
| 통합 코드 · 콘텐츠 체크아웃 | `systemctl --user show super-harness.service -p WorkingDirectory` · `PROP_HARNESS_CONTENT_ROOT` |
| 기물 데이터 / 선택 정본 | `~/.local/share/oprn/prop-harness` (`PROP_HARNESS_DATA`) · `~/.local/share/oprn/hand-interior-pick/picks.sqlite` (`HIP_DB`) |
| 호스트 공용 정본 | `~/.local/share/oprn/shared-content.sqlite` (`OPRN_SHARED_CONTENT_SQLITE`) |

고정 경로를 가정하지 말고 먼저 확인한다(서비스 전체 환경에는 비밀값이 있을 수 있어 출력하지 않는다).

```bash
systemctl --user show super-harness.service -p WorkingDirectory -p MainPID
git worktree list
curl --fail --silent http://127.0.0.1:18315/api/super-harness/status
curl --fail --silent http://127.0.0.1:18315/api/harness/suggestions
curl --fail --silent --compressed http://127.0.0.1:18315/api/harness/state
```

`shared.revision`(실제 공용 DB 판본)과 `publication.receipt`(마지막 게시 일꾼 결과)가 일치해야 반영 완료다. 공간 상태 확인에는 무거운 `/api/state` 대신 `/api/list`를 쓴다. 통합 서비스 계약은 [통합 문서](super-harness-integration.md)를 따른다.

## 2. API와 쓰기 영향

| 메서드·경로 | 요청/결과 | 영향 |
|---|---|---|
| `GET /api/harness/derive/<원본ID>` | 파생 창 기본값·기존 묶음/크기 | 읽기 (공백 등 URL 인코딩) |
| `GET /api/harness/suggestions` | `items`/`pending`/`alreadyOrdered` | 읽기 |
| `POST /api/harness/derive` | `{id, facing, state, loop, size, note}` → `ok`/`made` | 정의 갱신 + 유료 모델 제작 대기열 |
| `POST /api/harness/draw` | `ids`/`n`/`note`/`base`/`slot`/`round`/`rejects` | 새 판 제작·부분 재그림·메모 크기 변경 |
| `POST /api/harness/decide` | `id`/`round`/`choice`/`rejects`/`note` → `ok`/`children` | 사용자 선택·자식 저장·공용 게시 요청 |
| `POST /api/harness/publish` | `{}` | 현재 선택판 공용 재게시 |
| `GET /api/super-harness/materials[.zip]` | 실제 공용 킷·binding·revision·ZIP | 읽기 전용 |
| `POST /api/pick`, `/api/revert` | 옛 선택/되돌리기 API | 선택 변경 + 같은 공용 게시 대기열 |

- `400` 입력/후보/칸 오류 · `409` 오래된 판/중복 확정 · `500` 서버 실패 · `503` 공용 자료 읽기 실패. HTTP 실패 후에도 앞선 파일/자식 저장이 남을 수 있어 상태부터 다시 읽는다.
- 부분 재그림 예시: `{ids:["chair S #facing"], base:"h<N>-A", slot:"E", note:"등받이만 수정"}` (고정 칸 요청 금지).

## 3. 환경 변수

| 변수 | 기본·역할 |
|---|---|
| `PROP_HARNESS_CONTENT_ROOT` | 후보·v5·`new/` 정의·현재 시트 콘텐츠 체크아웃 |
| `SUPER_HARNESS_CODE_ROOT` | 공간 코드 override (기본 통합 체크아웃) |
| `PROP_HARNESS_DATA` | `~/.local/share/oprn/prop-harness` (판·작업지시서·대기열·baseline) |
| `HIP_DATA`, `HIP_DB`, `HIP_PICK` | `~/.local/share/oprn/hand-interior-pick` · `picks.sqlite` · export/import 폴더 |
| `OPRN_SHARED_CONTENT_SQLITE` | 기본 `~/.local/share/oprn/shared-content.sqlite` |
| `PROP_HARNESS_ENGINE` / `_CODEX_MODEL` / `_MODEL` / `_EFFORT` | 기본 `codex` / `gpt-6.1-sol` / `medium` |
| `PROP_HARNESS_REVIEW_EFFORT` / `_REVIEW2_MODEL` | `codex=medium, claude=high` / `claude-sonnet-5-5` |
| `PROP_HARNESS_PAR` / `_ATTEMPTS` / `_TIMEOUT` | `32` / `3` / `2400초` (`N_DEFAULT=2`, `DRAW_N=2`) |
| `SUPER_HARNESS_ORIGIN` | 기본 `http://127.0.0.1:18315` |
| `HAND_INTERIOR_PICKS_JSON` / `HAND_INTERIOR_PICKS=0` | 격리 굽기 선택 스냅샷 전달 / 선택 비활성화(운영 반영 금지) |

## 4. 읽기 전용 DB 점검

실행 중인 SQLite는 반드시 `mode=ro`로 필요한 행만 읽는다(직접 `UPDATE` 금지).

```python
from pathlib import Path
import sqlite3

pick_file = Path.home() / '.local/share/oprn/hand-interior-pick/picks.sqlite'
with sqlite3.connect(pick_file.as_uri() + '?mode=ro', uri=True) as db:
    print(db.execute('SELECT item_id,choice FROM current WHERE item_id=?', ('chair S',)).fetchone())

shared_file = Path.home() / '.local/share/oprn/shared-content.sqlite'
with sqlite3.connect(shared_file.as_uri() + '?mode=ro', uri=True) as db:
    print(db.execute('SELECT id,revision,updated_at FROM content_libraries WHERE id=?',
                     ('oprn-hand-interior-harness',)).fetchone())
```

ZIP 검증 시 `receipt.json.hashes`와 `library.json`은 파일 바이트 SHA-256이고, 모션 `.loop.json.sha256`은 RGBA 원시 픽셀 해시다.

## 5. 증상별 복구 및 운영 계약

| 증상 | 먼저 읽을 근거 | 대응과 피할 행동 |
|---|---|---|
| 제안 없음 | 원본 `kind`/`use`, 부모 메타, 선택, 기존 주문 | 새 원본은 선택 전 제외; 추측 자동 주문 금지 |
| 주문 ok지만 후보 없음 | `drawErrors`, `harness.sqlite` `rounds`/`runs`, 로그 | 비동기 오류 해결; 재주문 전 부분 생성 확인 |
| `lock`/`empty` 실패 | `rounds/h<N>/{brief.md,lock.json}`, `seed`/`base` | 대상 밖 칸 유지해 재제작; 검사 우회 금지 |
| 확정 409 / 500 | 현재 최대 `round`, `current`/`feedback`, 자식 파일 | 상태 재로드·대조; 일괄 rollback 가정 금지 |
| 모션 정지/미반영 | `.loop.png`/`.loop.json`, `items.animation`, `baked.json.skipped` | 띠 크기·RGBA hash·f0·속도 대조; 정지 대체 금지 |
| 공용 반영 실패 | `publication.error`, `shared-publish.log`, `baselines/<rev>` | 원인 해결 후 `shared_publish.py --force` 또는 화면 재시도; `picks.json` 수동 삭제 금지 |
| 새 checkout에서 후보 안 보임 | 실제 `PROP_HARNESS_CONTENT_ROOT`, DB 절대 경로 | git만으로 운영 데이터가 모이지 않음; 백업 대응 확인 |

- **제작 풀 환경 전달 (`harness.ensure_pool`)**: `systemd-run --user` transient service는 호출 프로세스 환경을 상속하지 않으므로 `ensure_pool`이 비비밀 경로·모델 설정을 `--setenv=KEY=VALUE`로 명시 전달한다. 풀 관리자만 교체할 때는 runtime drop-in `KillMode=process`로 살아 있는 자식 PID를 보존한 채 새 풀이 `_Adopted`로 이어받게 하며, 잘못된 경로에 쓰인 후보 파일은 `PROP_HARNESS_RECOVER_ROOT`로 정본 후보 폴더에 복사한다.
- **전용 테마 팔레트 검사·보고서 보존**: 전용 테마 v5 메타가 `objects: []`이면 `check_candidate.allowed`가 아틀라스를 열지 않고 공용 팔레트만 검사한다. native `_finish`는 기존 `.check.json`을 타임스탬프 사본으로 보존하며, 검사기 예외 시 옛 PASS를 재사용하지 않는다.
- **크기 변경·비정규 높이 게시 규칙**:
  - `install_picks._plan`은 `resize.json`이 있는 새 기물도 현재 geometry와 일치하면 `new_item_object`로 footprint·rise·collision·overlay를 함께 재구성해 굽는다.
  - 역사적 비정규 높이(resize 없는 정지 floor/wall, 폭 일치·원래 높이 +1~15px 초과)는 자르거나 늘리지 않고 상단에 투명행을 채워 16배수로 패킹한다(`REPORT.padded` 기록).
- **마을 기물 300종 배치 (`town_batch.py`)**: 명세·실행·공용 DB 연동 계약은 [interior-props.md](interior-props.md)를 따른다.
- **정적 UI 무중단 교체**: `web/index.html` · `web/super.html`만 바뀐 경우 파일 해시 확인 후 원자 교체(사본 `DATA/ui-backups/` 보관)하면 활성 공간 큐를 끊지 않는다.

## 6. 백업 · 이관 · PR 완료 기준

- **보존 대상**: `picks.sqlite` · `harness.sqlite` · `shared-publish.sqlite`(반드시 SQLite backup API 사용, 단순 `cp` 금지) + `PROP_HARNESS_DATA/{rounds,logs,baselines}` + 후보 폴더 + `new/{items,sets}.json` + `resize.json`/모션 부속 파일 + 공용 DB export.
- **복구 주의**: 새 서버 시작은 누락 선택의 공용 소급 등록을 실행하므로 읽기 전용 확인에 쓰지 않는다. 신구 서버를 같은 선택 DB·후보 폴더에서 동시 운영하지 않는다.
- **PR·검증 제한**: 사용자 명시 없는 `gates`/`vitest`/전체 `typecheck`/`stash` 금지. dirty 후보·`picks.json`을 `git add -A`로 섞지 않으며, 검증용 가짜 후보 주문·사용자 선택을 만들지 않는다.
