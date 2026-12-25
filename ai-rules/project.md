## 프로젝트

- 목적: 책과 페이지를 쓰고 발행하는 위키형 블로그
- 스택과 버전: Node 24 이상, TypeScript 5.9, Express 5, Nuxt 4, MySQL(mysql2), Redis, pnpm 10.30
- 설치 명령: `cd wikiblog && pnpm install --frozen-lockfile`
- 실행 명령: `cd wikiblog && pnpm dev:api`, `cd wikiblog && pnpm dev:web`
- 백엔드 경로: `wikiblog/apps/api/**`, `wikiblog/libs/**`
- 프론트엔드 경로: `wikiblog/apps/web/**`
- 테스트 경로: `wikiblog/apps/api/test/**`, `wikiblog/apps/web/test/**`
- 검사 명령: `cd wikiblog && pnpm typecheck && pnpm --filter @wikiblog/web typecheck && pnpm --filter @wikiblog/api test && pnpm --filter @wikiblog/web test`
- 테스트 조건: 통합 테스트는 `INTEGRATION_TESTS=1`과 실행 중인 MySQL, Redis, API가 필요하고, 없으면 건너뛴다. 준비 순서는 `.github/workflows/wikiblog-ci.yml`의 `integration` 작업을 따른다. 건너뛴 테스트는 통과로 적지 않는다.
- 문서 위치: 루트 `README.md`와 `wikiblog/README.md`. 두 파일은 내용이 같으므로 똑같이 고친다. 운영 절차는 `wikiblog/deploy/README.md`에 쓴다.
- 브랜치, 커밋, 병합 방식: (미입력)
- 본보기 파일: `wikiblog/apps/api/src/services/books.ts`. 입력 검증, 조회, 오류 변환을 짧은 함수로 나눈 점을 따른다.
- 수정 금지 파일: `wikiblog/apps/api/migrations/`의 기존 파일. 바꿀 때는 다음 번호의 파일을 새로 만든다.

### 이 프로젝트의 규칙

- API 폴더는 지금처럼 `routes`, `controllers`, `services`, `repositories`로 나눈다.
- 새 클래스는 `app.ts`처럼 생성자 주입으로 연결한다.
- 새 코드부터: 순환 검사나 발행 조건 같은 판정은 Repository가 아니라 순수 함수에 둔다.
- `v-html`에는 정화한 HTML만 넣는다.
- 오류는 `services/errors.ts`의 `HttpError`만 쓴다.
- API와 웹이 함께 쓰는 타입은 `wikiblog/libs`에 둔다.
