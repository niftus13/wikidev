# AI 공통 개발 지침

원본 한 벌로 Claude Code, Codex, ChatGPT, Gemini, Copilot에 같은 지침을 적용한다. 필요한 것은 Python 3.8 이상뿐이다.

## 가장 빠른 방법: 공통 지침 하나만 넣기

`rules/common.md` 하나로 요청 판단, 구현, 테스트, 검토, 문서, 보고까지 이어지게 만들었다. 다른 파일이나 `project.md`가 없으면 AI가 저장소에서 필요한 정보를 찾고, 문서에 든 영역별 핵심 규칙을 따른다.

| 도구 | 넣는 곳 |
| :- | :- |
| Codex, Antigravity CLI, Copilot(클라우드 에이전트, 코드 리뷰, VS Code, CLI) | 저장소 루트에 `AGENTS.md`라는 이름으로 복사 |
| Claude Code | 위와 같음. `CLAUDE.md`가 있으면 그 안에 `@AGENTS.md`를 적는다 |
| Copilot(GitHub.com, Visual Studio, JetBrains 등의 채팅) | `.github/copilot-instructions.md`라는 이름으로 복사 |
| Gemini CLI | `GEMINI.md`라는 이름으로 복사 |
| ChatGPT, Gemini 웹 채팅 | 대화 첫 메시지에 붙여 넣거나 파일로 첨부. 지침 칸의 글자 수가 부족하면 `chat.md`를 쓴다 |

그다음에는 평소처럼 "주문 취소 기능을 만들어 줘"라고 요청하면 된다. 정책이 불명확하거나 되돌리기 어려운 일이 필요할 때만 질문한다. 커밋과 PR은 요청할 때만 만들고, 아니면 초안을 준다.

여러 도구를 함께 쓰거나 결과를 더 맞추려면 아래처럼 전체를 적용한다.

## 파일 구성

항목마다 번호가 있어 "backend 18번"처럼 가리킬 수 있다.

| 파일 | 내용 | AI가 읽는 때 |
| :- | :- | :- |
| `project.md` | 프로젝트마다 다른 정보 | 항상 |
| `rules/common.md` | 진행 방법, 충돌할 때, 코드, 이름, 영역별 핵심, 금지, 답변 형식 | 항상 |
| `rules/backend.md` | 계층, API, 권한, DB, 캐시, 예약 작업, 실시간, 외부 호출 | 백엔드 작업 |
| `rules/frontend.md` | 컴포넌트, API 연동, 폼, 표시 | 프론트엔드 작업 |
| `rules/design-patterns.md` | 상황별로 쓸 패턴 | 새 클래스나 인터페이스, 이벤트를 만들거나 구조를 바꿀 때 |
| `rules/test.md` | 테스트 범위, 작성, 실행, 기록 | 동작을 바꾸거나 테스트할 때 |
| `rules/docs.md` | Notion과 저장소 문서 | 문서를 고치거나 기록할 때 |
| `rules/collaboration.md` | 브랜치, 커밋, PR, 리뷰, 배포, 인수인계 | 커밋, PR, 리뷰, 배포 |
| `skills/backend-feature` | 백엔드 기능을 만드는 순서 | 해당 Skill을 쓸 때 |
| `skills/frontend-feature` | 화면을 만드는 순서 | 해당 Skill을 쓸 때 |
| `skills/quality-review` | 고치지 않고 리뷰하는 순서 | 해당 Skill을 쓸 때 |
| `chat.md` | 웹 채팅에 붙여 넣는 요약 | 웹 채팅 |

모든 지침을 한 번에 읽히면 토큰이 많이 들고 놓치는 항목도 늘 수 있다. 그래서 `AGENTS.md`에는 `project.md`와 `common.md`만 넣는다. `common.md`에는 작업 종류마다 읽을 파일과 영역별 핵심 규칙이 있다. 영역별 지침의 핵심을 바꾸면 `common.md`의 "영역별 핵심"도 함께 고친다.

영역별 지침이 전달되는 방식은 도구마다 다르다.

| 도구 | 백엔드, 프론트엔드, 테스트 지침 | 디자인 패턴, 문서, 협업 지침 |
| :- | :- | :- |
| Claude Code | `project.md`에 적은 경로의 파일을 다룰 때 자동 | AI가 표를 보고 읽음 |
| Copilot (클라우드 에이전트, 코드 리뷰, VS Code, CLI 등) | 위와 같음 | AI가 표를 보고 읽음 |
| Codex, Gemini CLI | AI가 표를 보고 읽음 | AI가 표를 보고 읽음 |
| Copilot (GitHub.com과 Eclipse 채팅) | 공통 지침의 핵심만 적용 | 공통 지침의 핵심만 적용 |
| ChatGPT, Gemini 웹 채팅 | `all.md`를 첨부 | `all.md`를 첨부 |

표를 보고 읽는 방식은 AI가 파일을 열지 않을 수 있다. 그래도 공통 지침에 든 핵심 규칙은 적용된다. 답변의 "검증"에 적힌 파일 이름으로 확인하고, 빠졌으면 읽으라고 요청한다.

## 저장소에 적용하기

1. `ai-rules` 폴더를 저장소 루트에 복사한다.
2. `ai-rules/project.md`의 `(미입력)`을 채운다. 경로 세 가지를 적어야 영역별 지침이 자동으로 들어간다. 검사 명령, 본보기 파일, 용어표는 결과를 맞추는 데 가장 중요하다.
3. 필요 없는 영역은 `rules`에서 파일을 지운다. 예를 들어 화면이 없으면 `frontend.md`와 `skills/frontend-feature`를 지운다.
4. 저장소 루트에서 `python3 ai-rules/build.py`를 실행한다. Windows에서는 `py ai-rules/build.py`를 쓴다.
5. 생성된 파일과 `ai-rules` 폴더를 함께 커밋한다. 다른 사람은 저장소를 받기만 하면 같은 지침이 적용된다.

| 생성 파일 | 읽는 도구 |
| :- | :- |
| `AGENTS.md` | Codex, Copilot(VS Code, CLI, 클라우드 에이전트), Antigravity CLI |
| `CLAUDE.md` | Claude Code. `AGENTS.md`를 불러오는 한 줄만 있다 |
| `.github/copilot-instructions.md` | GitHub.com, Visual Studio, JetBrains, Eclipse, Xcode의 Copilot |
| `.claude/rules/ai-rules-*.md` | Claude Code. 해당 경로의 파일을 다룰 때 읽는다 |
| `.github/instructions/ai-rules-*.instructions.md` | Copilot. 해당 경로의 파일을 다룰 때 읽는다 |
| `.gemini/settings.json` | Gemini CLI가 `AGENTS.md`를 읽게 하는 설정 |
| `.agents/skills/` | Codex, Gemini CLI, Antigravity, Copilot의 Skill |
| `.claude/skills/` | Claude Code의 Skill |
| `ai-rules/all.md` | 모든 지침을 합친 파일. 웹 채팅에 첨부한다 |

직접 만든 `AGENTS.md`나 `CLAUDE.md`가 있으면 덮어쓰지 않고 알려 준다. 기존 `CLAUDE.md`를 계속 쓰려면 `@AGENTS.md` 한 줄을 넣는다. 새로 만들려면 필요한 내용을 `project.md`로 옮기고 `--force`를 붙인다. 기존 파일은 `.bak`으로 남는다. 같은 이름의 Skill이 이미 있으면 그대로 둔다. 원본을 지우고 다시 실행하면 그 원본으로 만든 지침과 Skill도 지운다.

VS Code의 로컬 채팅은 `.claude/rules`와 `.github/instructions`를 모두 읽을 수 있어 같은 지침이 두 번 들어갈 수 있다. 내용은 같으므로 결과가 어긋나지는 않는다.

## Skill 쓰기

이름을 넣지 않아도 공통 지침이 작업 종류에 맞는 Skill을 읽게 한다. 빠뜨렸으면 `backend-feature로 주문 취소 API를 만들어 줘`처럼 이름을 넣어 요청한다.

리뷰는 새 대화에서 `quality-review로 이 PR을 검토해 줘`라고 요청한다. 구현한 AI와 다른 AI를 쓰면 같은 실수를 놓칠 가능성을 줄일 수 있다. 사람의 검토와 테스트를 대신하지는 않는다.

## 웹 채팅에 적용하기

- **ChatGPT**: 프로젝트를 만들고 지침에 `chat.md` 내용을 붙여 넣은 뒤 `all.md`를 파일로 추가한다.
- **Gemini**: Gem을 만들고 지침에 `chat.md` 내용을 붙여 넣은 뒤 Knowledge에 `all.md`를 추가한다.

저장소의 지침이 바뀌어도 웹 채팅에는 자동으로 반영되지 않는다. 바뀔 때마다 다시 올린다. Skill을 쓰려면 `SKILL.md`를 첨부한다.

## Notion 연결하기

AI가 Notion을 직접 고치려면 사람마다 쓰는 AI 도구에 Notion을 연결하고 페이지 권한을 줘야 한다. 연결하지 않으면 AI는 고칠 페이지와 붙여 넣을 내용을 답변에 준다.

## 팀에서 쓰기

- **지침 변경:** `ai-rules`도 PR로 바꾸고 승인을 받는다. 생성 파일에서 충돌이 나면 원본의 충돌만 풀고 `build.py`를 다시 실행한다.
- **개인 취향:** Claude Code는 `~/.claude/CLAUDE.md`, Codex는 `~/.codex/AGENTS.md`, Gemini CLI는 `~/.gemini/GEMINI.md`에 둔다. 저장소 지침에는 넣지 않고, 개인 설정에는 팀 지침과 다른 개발 규칙을 넣지 않는다.
- **GitHub 설정:** 기본 브랜치를 보호해 PR, CI 통과, 1명 이상의 승인을 요구한다. `CODEOWNERS`에 `ai-rules`, 마이그레이션, 공개 API의 승인자를 지정한다.
- **책임:** AI가 만든 코드도 PR을 만든 사람이 읽고 설명할 수 있어야 한다.

## 자동 검사로 옮기기

지침은 AI가 어길 수 있다. 꼭 지켜야 하는 것은 검사로 막는다.

1. 포맷터, 린터, 타입 검사, 테스트를 한 번에 실행하는 명령을 만들고 `project.md`의 검사 명령에 적는다.
2. CI에서 PR마다 같은 명령과 `python3 ai-rules/build.py --check`를 실행한다. 뒤의 것은 원본과 생성 파일이 어긋나면 실패한다.
3. 커밋 전에 비밀 값을 검사하고 `.env`를 `.gitignore`에 넣는다.
4. 계층 규칙은 Java는 ArchUnit, TypeScript는 dependency-cruiser로 검사한다.
5. TypeScript는 린터로 `any`를 막는다. 막은 뒤에는 `frontend.md`에서 같은 항목을 지운다.

검사가 실제로 돌아가면 같은 내용의 지침은 지운다. 도구 사이의 차이는 `compare.md`의 같은 요청으로 비교한다.
