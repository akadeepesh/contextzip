<div align="center">

<img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/logo.svg" width="72" height="72" alt="">

# contextzip

### 코드베이스 전체를 무료 AI 채팅으로. 변경 사항은 다시 프로젝트로.

유료 플랜도, 코딩 에이전트도, API 키도 필요 없습니다.<br>
명령 하나로 무료 ChatGPT, Claude, Gemini에 맞는 파일만 골라 ZIP으로 묶습니다.<br>
다른 명령 하나로 AI의 답변을 내 수정 사항을 잃지 않고 프로젝트에 다시 씁니다.

[![PyPI](https://img.shields.io/pypi/v/contextzip?color=3fb950&label=pypi)](https://pypi.org/project/contextzip/)
[![npm](https://img.shields.io/npm/v/@contextzip/cli?color=3fb950&label=npm)](https://www.npmjs.com/package/@contextzip/cli)
[![VS Code](https://img.shields.io/badge/vs%20code-extension-3fb950)](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip)
[![Tests](https://img.shields.io/github/actions/workflow/status/akadeepesh/contextzip/tests.yml?branch=main&label=tests)](https://github.com/akadeepesh/contextzip/actions/workflows/tests.yml)
[![Downloads](https://static.pepy.tech/personalized-badge/contextzip?period=total&units=INTERNATIONAL_SYSTEM&left_color=GREY&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/contextzip)
[![License: MIT](https://img.shields.io/badge/license-MIT-3fb950.svg)](https://github.com/akadeepesh/contextzip/blob/main/LICENSE)
[![akadeepesh/contextzip MCP server](https://glama.ai/mcp/servers/akadeepesh/contextzip/badges/score.svg)](https://glama.ai/mcp/servers/akadeepesh/contextzip)

**[브라우저에서 사용해 보기](https://www.contextzipcli.com/?utm_source=github)** &nbsp;·&nbsp;
[문서](https://www.contextzipcli.com/docs/getting-started?utm_source=github) &nbsp;·&nbsp;
[CLI 레퍼런스](https://github.com/akadeepesh/contextzip/blob/main/CLI.md) &nbsp;·&nbsp;
[변경 기록](https://github.com/akadeepesh/contextzip/blob/main/CHANGELOG.md)

🌐 [English](https://github.com/akadeepesh/contextzip/blob/main/README.md) · [简体中文](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.zh-CN.md) · [日本語](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ja.md) · **한국어** · [Español](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.es.md) · [Português](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.pt-BR.md) · [Русский](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ru.md)

</div>

> [!NOTE]
> 이 문서는 영어 README의 번역본으로, 최신 내용이 늦게 반영될 수 있습니다. 내용이 다르면 [영어 원본](https://github.com/akadeepesh/contextzip/blob/main/README.md)을 기준으로 합니다. 명령어와 터미널 출력은 영어 그대로 둡니다.

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/readme-demo.svg" width="100%" alt="세 단계. 패킹: cz가 37,949개 파일을 스캔해 중요한 62개를 묶는다. 붙여넣기: AI 채팅에 ZIP을 첨부하고 변경 사항 ZIP을 돌려받는다. 적용: cz apply가 변경 사항을 프로젝트에 병합하고 내 수정 사항도 유지한다.">
</p>

```bash
pip install contextzip      # or: npm i -g @contextzip/cli  ·  brew install akadeepesh/tap/contextzip
cz                          # zip the right files and put the ZIP on your clipboard
cz apply                # write the AI's reply back into your project
```

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/contextzip-demo.gif" width="100%" alt="터미널 데모: cz가 Vite + FastAPI 앱의 10개 파일을 묶고 2,411개(node_modules, .git, .env)를 제외한다. AI가 답한 뒤 cz apply가 3개 파일을 쓰고 backend/main.py를 사용자의 수정 사항과 병합한다.">
</p>

<p align="center">
  설치가 싫다면? <a href="https://www.contextzipcli.com/?utm_source=github">contextzipcli.com에 폴더를 끌어다 놓으세요</a>. 브라우저 안에서 묶이고, 업로드되지 않습니다.<br>
  <a href="https://youtu.be/9FnYfyB3qd8">▶ 전체 과정을 72초 만에 보기</a>
</p>

---

## 왜 필요한가

웹 AI 채팅에서 코딩할 때는 매번 같은 일로 시작합니다. 관련 파일을 찾고, `node_modules`를 손으로 빼고, 압축하고, 업로드합니다. 그다음이 더 느립니다. AI가 고친 내용을 파일마다 올바른 폴더로 복사해 넣고, 그사이 내가 바꾼 것을 덮어쓰지 않았기를 바라야 합니다.

contextzip은 이 양방향을 모두 처리합니다.

| | |
|---|---|
| **스택을 이해합니다** | Next.js, Django, Spring Boot부터 .NET, Laravel, Flutter, C++까지 62개 언어와 프레임워크. 각각 무엇을 뺄지에 대한 규칙이 있고, 모노레포에는 해당하는 규칙이 모두 적용됩니다. |
| **잡음을 걸러냅니다** | 의존성, 빌드 결과물, 캐시, lock 파일, 바이너리, 그리고 `.gitignore`에 있는 모든 것. 이 프로젝트의 웹사이트 저장소에서는 37,949개 중 37,887개 파일이 제외됩니다. |
| **비밀 정보는 보내지 않습니다** | `.env`, 개인 키, 클라우드 자격 증명, Terraform state는 제외됩니다. 일부러 `.env`를 포함하면 키는 남고 모든 값은 `[REDACTED]`가 됩니다. |
| **파일로 붙여넣습니다** | ZIP이 폴더 구조 그대로 실제 파일로 클립보드에 들어갑니다. Claude, ChatGPT, Gemini에서 Ctrl+V 하면 첨부됩니다. |
| **변경 사항을 가져옵니다** | `cz apply`가 돌아온 각 파일의 위치를 찾아, 보낼 때의 스냅샷과 3-way 병합합니다. 충돌이나 잘린 파일은 여러분의 결정을 기다립니다. |
| **내 컴퓨터에만 머뭅니다** | 텔레메트리 없음. 패킹과 적용은 네트워크 요청을 전혀 하지 않습니다. |

## 다른 도구와 비교

다른 도구들은 저장소를 AI가 읽을 하나의 텍스트 파일로 만듭니다. contextzip은 실제 파일을 보내며, 핵심 역할은 돌아오는 길입니다.

| | contextzip | [repomix](https://github.com/yamadashy/repomix) | [gitingest](https://github.com/coderamp-labs/gitingest) | [code2prompt](https://github.com/mufeedvh/code2prompt) |
|---|---|---|---|---|
| 출력 | 실제 파일의 ZIP | 하나의 텍스트 파일(XML, Markdown, JSON) | 하나의 텍스트 요약 | 템플릿 기반 프롬프트 하나 |
| AI 변경 사항을 다시 적용 | **예**, 3-way 병합 | 아니요 | 아니요 | 아니요 |
| 답변을 저장소에 풀 리퀘스트로 | **예** | 아니요 | 아니요 | 아니요 |
| 제외 대상 | 62개 스택 규칙 + `.gitignore` | 기본 목록 하나 + `.gitignore` | `.gitignore`와 사용자 패턴 | `.gitignore`와 사용자 glob |
| 비밀 정보 | 제외, 포함 시 가림 | 의심스러운 파일은 건너뜀 | 문서에 언급 없음 | 문서에 언급 없음 |
| 클론 없이 원격 저장소 | GitHub, GitLab, Bitbucket | GitHub | GitHub | 문서에 언급 없음 |
| 실행 환경 | 터미널, 브라우저, VS Code, MCP | 터미널, 브라우저, MCP | 터미널, 브라우저 | 터미널, MCP |

AI가 저장소를 *읽기만* 하면 된다면 어느 것이든 괜찮고, 텍스트 파일 하나는 ZIP보다 붙여넣을 수 있는 곳이 많습니다. repomix는 코드를 시그니처만 남기도록 압축할 수도 있는데, contextzip은 아직 지원하지 않습니다. AI의 수정 사항을 내 코드로 가져오고 싶다면, 그게 바로 contextzip의 용도입니다.

<sub>다른 열의 내용은 2026년 10월 기준 각 프로젝트의 문서에서 가져왔습니다. <a href="https://github.com/akadeepesh/contextzip/issues/new/choose">정정은 언제든 환영합니다.</a></sub>

## 설치

```bash
pip install contextzip                    # Python 3.9+   (also: pipx install, uv tool install)
npm install -g @contextzip/cli            # no Python needed, any OS
brew install akadeepesh/tap/contextzip    # macOS, Linux
```

어떤 방법이든 같은 일을 하는 두 명령 `contextzip`과 더 짧은 `cz`가 설치됩니다. 나중에 업데이트하려면 `contextzip update`를 실행하세요.

**탭 자동 완성:** `cz completions --install`이 사용 중인 셸(bash, zsh, fish, PowerShell)에 두 명령 이름 모두의 자동 완성을 설정합니다. 새 터미널을 열면 `cz ap<Tab>`이 `cz apply`로 완성됩니다. 뭔가 안 되면 `cz doctor`가 설치를 점검합니다.

<details>
<summary><b>다른 설치 방법</b>: Scoop, 직접 다운로드, VS Code, MCP, 설치 없이 사용해 보기</summary>

<br>

```bash
# Windows (Scoop)
scoop bucket add contextzip https://github.com/akadeepesh/scoop-bucket
scoop install contextzip

# Try it once, nothing stays installed
npx @contextzip/cli
uvx contextzip
pipx run contextzip
```

- **직접 다운로드:** [최신 릴리스](https://github.com/akadeepesh/contextzip/releases/latest)에서 아카이브를 받아 압축을 풀고 `contextzip` 폴더를 PATH에 추가합니다. Windows x64, macOS(Apple Silicon, Intel), Linux x64/arm64(glibc 2.35 이상) 빌드가 있습니다.
- **VS Code:** [Marketplace에서 contextzip 설치](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip) 또는 `code --install-extension contextzip.contextzip` 실행. CLI가 포함되어 있습니다.
- **AI 에이전트:** `pip install "contextzip[mcp]"` 후 `contextzip mcp`를 MCP 서버로 등록합니다(Python 3.10+).
- **설치 없이:** [contextzipcli.com](https://www.contextzipcli.com/?utm_source=github).

</details>

<details>
<summary><b>"<code>cz</code> is not recognized" / "command not found"</b></summary>

<br>

pip가 contextzip을 설치했지만 `cz` 명령을 터미널이 찾지 않는 폴더에 넣었습니다. Windows의 Microsoft Store판 Python, macOS와 Linux의 `pip install --user`에서 흔히 일어납니다. Python 자체는 항상 동작하니 contextzip이 PATH를 고치게 하세요:

```bash
python -m contextzip setup-path     # macOS / Linux: python3 -m contextzip setup-path
```

Windows에서는 해당 폴더를 사용자 PATH에 추가합니다(관리자 권한 불필요). macOS와 Linux에서는 셸 시작 파일에 한 줄을 추가합니다. 새 터미널을 열면 `cz`가 동작합니다. 그전까지는 `python -m contextzip`으로 `cz`가 하는 모든 일을 할 수 있습니다. pipx로 설치했다면 `pipx ensurepath`, uv라면 `uv tool update-shell`을 실행하세요.

</details>

## 빠른 시작

```bash
cd ~/projects/my-app
cz
```

플래그는 필요 없습니다. contextzip이 프레임워크를 감지하고, 잡음을 걸러내고, `codebase.zip`을 만들어 클립보드에 복사합니다:

```text
contextzip · my-app   Next.js + FastAPI (backend/)

  44 files   186 KB → 63 KB zip   46,210 tokens

  src/app/           18,200  ████████████░░░░░░░░  39%
  src/components/    12,100  ████████░░░░░░░░░░░░  26%
  backend/api/        9,800  ██████░░░░░░░░░░░░░░  21%
  3 more folders      6,110  ████░░░░░░░░░░░░░░░░  14%

  Fits      Claude ≈23%  ·  ChatGPT 36%  ·  Gemini ≈5%
  Left out  36,176 files: node_modules/ (35,120), .next/ (904), 3 secret files

✓ On your clipboard. Paste it into Claude or ChatGPT.   snapshot #14
  When the AI replies, run: cz apply
```

파이프나 CI에서, 또는 `--plain`을 쓰면 같은 실행이 단계마다 한 줄의 평문을 출력합니다. ZIP을 AI 도구에 붙여넣고 원하는 것을 요청한 뒤, 파일이 돌아오면:

```bash
cz apply
```

가장 자주 쓰는 명령:

```bash
cz --dry-run --verbose              # preview every included and excluded file, write nothing
cz --git-changes                    # only what you've changed
cz pick                             # choose files in a tree, then Enter packages them
cz include src/ app/                # only these folders
cz exclude tests/ '*.snap'          # everything except these
cz include src/ .env                # .env too, with its values redacted
cz --prompt "fix the login redirect bug"    # only the files this task needs
cz github.com/user/repo             # a GitHub, GitLab or Bitbucket repo, without cloning it
cz --here                           # only the folder you're in (monorepos)
cz stacks                           # the languages and frameworks it recognises
```

## AI 변경 사항 적용하기

```bash
cz apply              # picks up a ZIP from .contextzip/inbox/
cz apply fix.zip      # or point at one directly
cz apply --dry-run    # preview without writing anything
```

AI 도구가 돌려주는 ZIP의 모양은 제각각입니다. 폴더 하나로 더 감싸져 있거나, 하위 폴더 기준이거나, 평평하게 펼쳐져 있거나, Windows 경로 구분자를 쓰기도 합니다. 그래도 `apply`는 각 파일을 프로젝트의 실제 위치에 맞춥니다.

contextzip이 만드는 모든 ZIP은 로컬 **스냅샷**으로 보관됩니다(업로드되지 않음). 답변이 오면 각 파일의 세 버전을 비교합니다. 보낸 것, 지금 디스크에 있는 것, 돌아온 것입니다.

| 상태 | 의미 | 기본 동작 |
|---|---|---|
| **New** / **Modified** | 새 파일, 또는 AI만 수정 | 씀 |
| **Merged** | 양쪽이 서로 다른 곳을 수정 | 씀(3-way 병합) |
| **Unchanged** | 이미 동일(이미 적용한 변경 포함) | 건너뜀 |
| **Conflict** | 양쪽이 같은 줄 또는 인접한 줄을 수정 | 결정 필요 |
| **Partial** | AI가 줄인 파일을 돌려줌(`// ... rest unchanged`) | 결정 필요 |
| **Moved** | AI가 이동 또는 이름 변경 | 새 경로에 씀. 따로 말하지 않으면 기존 파일은 유지 |
| **Drifted** / **Deleted** / **Untracked** / **Ambiguous** / **Delete requested** | 여러분 없이는 안전하게 적용할 수 없음 | 결정 필요 |

결정이 필요할 때는 고를 수 있습니다. 안전한 변경을 먼저 적용, 브라우저에서 나란히 검토(`--review`), VS Code 병합 편집기에서 해결(`--editor`), 또는 모두 적용. 줄바꿈 문자 차이는 변경으로 치지 않고, 가려진 비밀 값이 자리표시자로 덮어써지는 일은 없으며, 파일은 명시적으로 허락했을 때만 삭제됩니다.

각 ZIP에는 짧은 `CONTEXTZIP.md`도 들어 있어, 깔끔하게 적용되도록 AI에게 답하는 방법을 알려 줍니다. 완전한 파일, 같은 경로, 이동과 삭제 목록입니다.

## 비밀 정보

스택과 관계없이 모든 프로젝트에서 비밀 파일은 제외됩니다: `.env`와 `.env.*`, `*.pem`, `*.key`, 키스토어, SSH 개인 키, `.npmrc`, `.netrc`, 클라우드 자격 증명 파일, kubeconfig, Terraform state.

AI가 어떤 설정이 있는지 알아야 할 때는 그 파일을 일부러 포함하세요. 키와 주석은 남고, 값은 남지 않습니다:

```bash
# .env on disk                          # .env in the ZIP
DATABASE_URL=postgres://u:pw@db/app     DATABASE_URL=[REDACTED]
export API_KEY="sk-live-…"  # prod      export API_KEY="[REDACTED]"  # prod
```

Spring Boot의 `application.properties`와 `application.yml`은 항상 같은 방식으로 가려집니다. AI에게 필요한 설정이면서 실제 비밀번호가 자주 들어 있기 때문입니다:

```bash
# application.properties on disk                       # in the ZIP
spring.datasource.url=jdbc:postgresql://app:pw@db/app   spring.datasource.url=jdbc:postgresql://app:[REDACTED]@db/app
spring.datasource.password=hunter2                      spring.datasource.password=[REDACTED]
jwt.secret=${JWT_SECRET:dev-secret}                     jwt.secret=${JWT_SECRET:[REDACTED]}
```

파일이 돌아오면 `apply`가 실제 값을 유지합니다. `limits.redact_secrets: true`를 설정하면 일반 파일에 하드코딩된 API 키, 토큰, 개인 키 블록도 가립니다. 민감한 프로젝트를 공유하기 전에 `cz --dry-run --verbose`로 무엇이 들어가는지 정확히 확인할 수 있습니다.

## 스택

contextzip은 마커 파일(`package.json`, `pyproject.toml`, `pom.xml`, `*.csproj`, `composer.json`, `pubspec.yaml`, `Cargo.toml`, `go.mod`)과 거기 적힌 의존성으로 스택을 인식합니다. 몇 단계 아래까지 살피고 워크스페이스 파일도 읽으므로, React 프론트엔드와 Spring Boot 백엔드가 있는 모노레포에는 두 규칙이 모두 적용됩니다. 프로젝트 파일이 없는 스크립트 폴더는 파일 종류로 인식합니다.

| 생태계 | 인식하는 프레임워크 | 제외 대상 예시 |
|---|---|---|
| **JavaScript / TypeScript** | Next.js, Nuxt, SvelteKit, Astro, Remix, Gatsby, Angular, Vue, Svelte, Vite, NestJS, Expo, React Native, Electron, Tauri, Bun, Deno | `node_modules/`, `.next/`, `.nuxt/`, `.svelte-kit/`, `dist/`, `coverage/`, lock 파일, `*.min.js` |
| **Python** | Django, FastAPI, Flask, Jupyter | `__pycache__/`, `.venv/`, `*.pyc`, `.pytest_cache/`, `*.egg-info/`, 모델 가중치 |
| **Java / Kotlin / Scala / Clojure** | Spring Boot, Android | `target/`, `build/`, `.gradle/`, `*.class`, `*.jar`, 빌드 래퍼, IDE 파일 |
| **C# / .NET** | Unity | `bin/`, `obj/`, `.vs/`, `*.nupkg`; Unity: `Library/`, `*.meta`, 씬과 프리팹 |
| **PHP** | Laravel, Symfony, WordPress | `vendor/`, `composer.lock`, `storage/framework/`, `var/`, WordPress 코어와 `wp-config.php` |
| **Swift / Dart** | Xcode, SwiftPM, CocoaPods, Flutter | `.build/`, `DerivedData/`, `Pods/`, `*.pbxproj`, `.dart_tool/`, `*.g.dart` |
| **C / C++** | CMake, Meson, Autotools, MSBuild, Bazel | `build/`, `cmake-build-*/`, `CMakeCache.txt`, `*.o`, `*.obj`, `bazel-*/` |
| **Rust, Go, Zig, Nim** | | `target/`, `Cargo.lock`, `vendor/`, `go.sum`, `zig-out/` |
| **Ruby** | Rails, Jekyll | `vendor/bundle/`, `tmp/`, `log/`, `storage/`, `_site/` |
| **Elixir / Erlang** | Phoenix | `_build/`, `deps/`, `mix.lock`, `*.beam` |
| **Haskell, OCaml, R, Julia, Lua, Perl** | | `dist-newstyle/`, `_build/`, `renv/library/`, `Manifest.toml` |
| **기타** | Terraform, Foundry, Hardhat, Godot, Unreal Engine, Hugo | `*.tfvars`, `.terraform.lock.hcl`, `out/`, `artifacts/`, `.godot/`, `Intermediate/` |

`cz stacks`는 62개 전체를, `cz stacks laravel`은 하나의 스택이 제외하는 모든 것을 보여 줍니다. 쓰는 스택이 없나요? [요청](https://www.contextzipcli.com/request-language?utm_source=github)하거나 [직접 추가](https://github.com/akadeepesh/contextzip/blob/main/CONTRIBUTING.md#adding-a-new-language-or-framework)하세요. 테이블 항목 하나와 테스트 케이스 하나면 됩니다.

## 더 많은 사용법

### 브라우저에서

[contextzipcli.com](https://www.contextzipcli.com/?utm_source=github)은 CLI와 같은 코드를 페이지 안에서 실행합니다.

- **폴더를 끌어다 놓으면** 로컬에서 묶입니다. 파일은 내 컴퓨터를 떠나지 않습니다.
- **저장소 링크를 붙여넣으면** 공개 저장소를 묶습니다. 단축 방법: 저장소 URL 앞에 `contextzipcli.com/`을 붙이세요. 예: `contextzipcli.com/github.com/user/repo`.
- **AI 답변을 폴더에 적용**(Chrome, Edge): 폴더와 ZIP을 고르고 계획을 검토하면 안전한 변경이 기록됩니다.

### 클론 없이 저장소를

```bash
cz github.com/pallets/click
cz https://github.com/pallets/click/tree/main/src     # one branch, one folder
cz gh:you/private-repo --ref dev
cz gitlab.com/group/project                           # or gl:group/project
cz bitbucket.org/team/repo                            # or bb:team/repo
```

contextzip은 호스트 API로 커밋 하나를 내려받아 다른 프로젝트처럼 묶습니다. 비공개 저장소는 `GITHUB_TOKEN`(또는 `gh` 로그인), `GITLAB_TOKEN`, `BITBUCKET_TOKEN`을 사용하며, 토큰은 해당 호스트에만 전송됩니다. GitHub 저장소라면 `cz apply reply.zip --pr`이 AI의 변경을 커밋하고 **풀 리퀘스트를 엽니다**. 푸시 권한이 없으면 먼저 포크합니다.

### VS Code 확장

[VS Code용 contextzip](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip)은 CLI를 포함하고 있어 Python 없이 동작합니다. 탐색기의 오른쪽 클릭 메뉴에서 프로젝트, 선택 항목, git 변경, GitHub 저장소를 묶을 수 있습니다. AI의 ZIP이 다운로드 폴더에 도착하면 확장이 적용을 제안합니다. 각 파일의 상태는 **AI Changes** 뷰에 표시되고, 안전한 변경은 한 번에 적용되며, 충돌은 3-way 병합 편집기에서 열립니다.

### AI 에이전트용 MCP 서버

```bash
pip install "contextzip[mcp]"      # Python 3.10+
```

```json
{"mcpServers": {"contextzip": {"command": "contextzip", "args": ["mcp"]}}}
```

이제 에이전트가 프로젝트나 저장소를 묶고, 답변을 미리 보고 적용하고, 스냅샷을 나열하고, 풀 리퀘스트를 열 수 있습니다. 모든 도구는 [CLI.md](https://github.com/akadeepesh/contextzip/blob/main/CLI.md#contextzip-mcp)를 참고하세요.

### 작업에 필요한 파일 고르기

```bash
cz --prompt "add rate limiting to the login endpoint"
```

작업을 설명하면 contextzip이 그 단어를 파일에서 검색해 가장 잘 맞는 파일을 최대 10개까지 묶습니다. 검색은 내 컴퓨터에서 실행되며 API 키가 필요 없고 아무것도 전송하지 않습니다. ZIP에는 작업을 설명하는 `prompt.txt`도 들어가고, `--dry-run`을 쓰면 어떤 파일이 왜 선택되는지 볼 수 있습니다.

기본적으로 단어를 비교하므로 코드에서 쓰는 단어를 사용하세요. "rate limit the login view"가 "stop people guessing passwords"보다 잘 작동합니다. "sign in"으로 `authenticate`도 찾는 것처럼 의미로도 파일을 찾게 하려면 스마트 검색을 켜세요:

```bash
cz config --smart-search      # 32 MB를 한 번만 내려받고, 이후에는 오프라인으로 작동
```

스마트 검색도 내 컴퓨터에서 실행됩니다. pip으로 설치했다면 numpy도 필요합니다: `pip install "contextzip[search]"`.

Gemini API 키를 설정했다면 [Gemini](https://ai.google.dev/)가 대신 파일을 고릅니다. 파일의 **경로와 크기**, 프롬프트, 감지된 스택만 전송되고 파일 내용은 절대 전송되지 않습니다. 항상 내 컴퓨터에서 검색하려면 `"ai"` 안에 `"provider": "local"`을 설정하세요.

### 직접 파일 고르기

```bash
cz pick
```

```text
contextzip pick · my-app                    44 of 312 files · 186 KB · 46,210 tokens
Fits  Claude ≈23% · ChatGPT 36% · Gemini ≈5%
──────────────────────────────────────────────────────────────────────────────────────
 ▾  [x] src/                                  38 files                    41,300
    ▸  [x] app/                               12 files                    18,200
    ▸  [-] components/                        9 of 14 files               12,100
       [x] main.tsx                                                          420
 ▸  [ ] docs/                                 left out
    [ ] big-export.json                       large                       2.1 MB
```

터미널 전체 화면 트리입니다. 스페이스바(또는 마우스)로 파일과 폴더를 체크하고, `/`로 필터링하며, 토큰 합계와 모델 적합도가 바뀌는 것을 바로 볼 수 있습니다. Enter를 누르면 체크한 것만 묶고, `w`는 프로젝트 기본값으로 저장합니다. 폴더를 체크해도 규칙이나 `.gitignore`가 제외하는 것(`node_modules/`, `.env`)은 딸려 오지 않습니다. 그런 파일은 직접 체크해야 포함되며, 그래도 비밀 파일은 가려집니다. 인자 없이 `cz include`나 `cz exclude`를 실행해도 이 화면이 열립니다.

또는 브라우저 탭에서 포함/제외를 설정하세요:

```bash
cz config --ui
```

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/config-ui.png" width="820" alt="설정 UI: 이 ZIP 중 4.4 MB는 아마 코드가 아니라고 알려 주며 큰 파일, PDF, 데이터베이스 파일 등을 빼자고 제안하는 패널. 그 아래 폴더별 파일 수와 크기가 표시된 프로젝트 체크박스 트리.">
</p>

ZIP에 넣을 것을 체크하는 로컬 브라우저 탭입니다. 폴더별 크기를 보여 주고, 코드가 아닐 법한 것을 짚어 주며, 선택을 `.contextzip/config.json`에 저장합니다. 서버는 `127.0.0.1`에만 바인딩되고, 일회용 세션 토큰이 필요하며, 작업이 끝나면 스스로 종료됩니다.

### 뭔가 깨지는 순간 묶기

```bash
cz watch -- npm run dev
```

contextzip이 명령을 실행하고 출력을 지켜봅니다. 스택 트레이스가 나타나면(Python, Node.js, Java/Kotlin 오류 인식) `D`를 눌러 오류, 바로 쓸 수 있는 프롬프트, 트레이스에 나온 소스 파일이 담긴 ZIP을 받으세요.

## 명령 레퍼런스

| 명령 | 하는 일 |
|---|---|
| `cz` | 스택을 감지하고 잡음을 걸러 프로젝트를 묶음 |
| `cz pick` | 터미널 트리에서 파일 선택, 실시간 토큰 합계 |
| `cz include PATH…` | 이 경로**만** 묶음 |
| `cz exclude PATTERN…` | 이 패턴을 **제외한** 모든 것을 묶음 |
| `cz --git-changes` | 수정·스테이징·추적되지 않은 파일만 묶음 |
| `cz --prompt "task"` | 작업에 필요한 파일만 묶기 |
| `cz tokens [PATH…]` | 토큰이 어디에 쓰이는지, Claude·ChatGPT·Gemini에 들어가는지 표시 |
| `cz github.com/user/repo` | GitHub·GitLab·Bitbucket 저장소를 클론 없이 묶음 |
| `cz apply [ZIP]` | AI가 돌려준 ZIP을 프로젝트에 안전하게 씀 |
| `cz apply ZIP --pr` | GitHub 저장소에 대한 AI 답변을 풀 리퀘스트로 보냄 |
| `cz snapshots` | 보낸 것 목록(답변 병합의 기준) |
| `cz init` | 프로젝트 설정: 무엇이 묶이는지 보고 기본값 저장 |
| `cz stacks` | contextzip이 인식하는 언어와 프레임워크 목록 |
| `cz doctor` | 이 컴퓨터에서 모든 것이 동작하는지 점검 |
| `cz completions --install` | bash, zsh, fish, PowerShell 탭 자동 완성 |
| `cz watch -- COMMAND` | 명령을 실행하고 오류가 나면 디버그 컨텍스트를 묶음 |
| `cz config …` | 스마트 검색, 워크스페이스 위치, 선택 사항인 Gemini 키, 시각적 설정 UI |
| `cz mcp` | AI 에이전트용 MCP 서버 실행 |
| `cz update` | 최신 릴리스로 업데이트 |
| `cz setup-path` | pip가 `cz`를 PATH에 넣지 않았을 때 해결 |

<details>
<summary><b>실행 플래그</b> (<code>cz</code>, <code>include</code>, <code>exclude</code>에서 사용)</summary>

<br>

| 플래그 | 단축 | 설명 |
|---|---|---|
| `--include PATH` | `-i` | 이 경로 아래 파일만 포함. 제외된 경로(예: `.env`)를 지정하면 다시 포함됨. 반복 가능. |
| `--exclude PATTERN` | `-e` | 추가 제외 패턴(gitignore 문법). 반복 가능. |
| `--prompt TEXT` | `-p` | 이 작업에 필요한 파일만 묶기. |
| `--git-changes` | | git이 변경됐다고 보고한 파일만 포함. |
| `--dry-run` | `-n` | ZIP을 만들지 않고 무엇이 포함될지 표시. |
| `--output FILE` | `-o` | ZIP을 정확히 이 경로에 씀. |
| `--no-clipboard` | | ZIP을 클립보드에 복사하지 않음. |
| `--no-gitignore` | | `.gitignore`를 무시하고 내장 규칙만 사용. |
| `--verbose` | `-v` | 포함·제외된 모든 파일을 나열. |
| `--here` | | 현재 폴더만 묶음. |
| `--from REPO` | | 원격 저장소를 묶음(또는 저장소를 맨 앞에: `cz github.com/user/repo`). |
| `--ref REF` | | `--from`의 브랜치, 태그, 커밋. |
| `--max-tokens N` | | 토큰 예산(`150k`, `1.5m`). 넘으면 아무것도 쓰지 않음. |
| `--trim` | | 예산과 함께: 들어갈 때까지 생성 파일, 데이터, 테스트, 문서 순으로 제외. |
| `--for MODEL` | | ZIP이 이 모델에 들어가는지 표시: `claude`, `chatgpt`, `gemini`. 반복 가능. 기본: 전부. |
| `--plain` | | 단계마다 한 줄, 막대와 색 없음. 출력을 파이프할 때도 이 형식. |
| `--json` | | 터미널 출력 대신 JSON 객체 하나를 출력(에디터, 스크립트용). |

</details>

모든 명령은 `-h`를 지원합니다. 모든 하위 명령의 모든 플래그는 **[CLI.md](https://github.com/akadeepesh/contextzip/blob/main/CLI.md)** 또는 [온라인 레퍼런스](https://www.contextzipcli.com/docs/cli?utm_source=github)를 참고하세요.

## 설정

두 설정 파일 모두 선택 사항입니다. 프로젝트별 설정은 `.contextzip/config.json`에 있으며, 직접 편집하거나 `cz config --ui`로 편집합니다.

```jsonc
{
  "always_include": ["docs/architecture.md"],  // force-include, even if a rule or .gitignore excludes it
  "always_exclude": ["*.snap", "fixtures/"],   // a standing --exclude on every run
  "workspace_location": "git-root",            // "git-root" | "cwd" | "/some/path"
  "ai": {
    "enabled": true,
    "provider": "local",                       // never ask Gemini, even if you have a key
    "max_files": 10,                           // the most files --prompt may pick
    "prompt_template": "We use pytest, not unittest."  // prepended to every prompt.txt
  },
  "limits": {
    "max_file_size_mb": 1,                     // threshold for "large file" warnings
    "redact_secrets": false                    // also mask secret-looking values in ordinary files
  },
  "snapshots": { "keep": 10, "max_age_days": 14 },  // history apply merges against
  "zip_guide": true,                           // add CONTEXTZIP.md to every ZIP
  "tokens": {
    "max": 150000,                             // a token budget for every run, like --max-tokens
    "windows": { "claude": 500000 },           // your own context window per --for name
    "show_fit": true                           // print the "Fits" line
  }
}
```

`.contextzip/`은 기본적으로 git에서 무시됩니다. 팀과 설정을 공유하려면 파일을 명시적으로 커밋하세요: `git add -f .contextzip/config.json`. Gemini API 키와 개인 기본값은 프로젝트 밖(`~/.config/contextzip/` 또는 `%APPDATA%\contextzip\`)에 있어 커밋되지 않습니다. 전체 가이드는 [contextzipcli.com/docs/configuration](https://www.contextzipcli.com/docs/configuration?utm_source=github)에 있습니다.

### 어떤 규칙이 우선하나

서로 충돌하면 더 구체적인 쪽이 이깁니다:

1. **입력한 명령.** `exclude` / `--exclude`는 항상 제외합니다. `include` / `--include`는 범위를 정하며, 지정한 파일이나 폴더는 `.env`이든, `.gitignore`에 있든, 설정에서 제외되든 포함됩니다.
2. **프로젝트 설정:** `always_include`, 그다음 `always_exclude`.
3. **`.gitignore`.** 그 안의 `!pattern`은 내장 규칙이 빼는 파일(예: `!.env.example`)을 되살립니다.
4. 감지된 스택의 **내장 규칙**.

폴더를 포함하는 것은 범위 지정이지 덮어쓰기가 아닙니다. `cz include src/`도 `src/.env`와 `src/` 안에서 `.gitignore`가 무시하는 것은 제외합니다. 포함하려면 파일 자체를 지정하세요. 어떤 경로로든 ZIP에 들어간 비밀 파일은 값이 가려집니다.

<details>
<summary><b>항상 제외되는 것</b></summary>

<br>

스택과 관계없이 **모든** 프로젝트에, `--git-changes` 모드에서도 적용됩니다:

- **비밀 정보와 자격 증명:** `.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `*.keystore`, `*.ppk`, SSH 개인 키(`id_rsa`, `id_ed25519` 등), `.npmrc`, `.netrc`, `.pypirc`, `.pgpass`, Docker 인증 설정, `.aws/credentials`, 서비스 계정과 `*credentials*.json` 파일, kubeconfig
- **인프라 state:** `*.tfstate`, `.terraform/`
- **버전 관리와 에디터:** `.git/`, `.svn/`, `.hg/`, `.vscode/`, `.idea/`, 스왑 파일, `.DS_Store`
- **로그, 캐시, 임시 파일:** `*.log`, `logs/`, `.cache/`, `tmp/`, `*.tmp`, `*.bak`
- **바이너리와 미디어:** 실행 파일, 공유 라이브러리, 이미지, 동영상, 오디오, 폰트, 아카이브
- **프로젝트 상용구:** `CHANGELOG`, `LICENSE`, `CONTRIBUTING`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, GitHub issue/PR 템플릿

다시 포함하려면 `cz include .env`로 지정하거나, `always_include`에 적거나, `cz config --ui`에서 체크하거나, `.gitignore`에서 무시를 해제하세요(`!.env.example`).

</details>

<details>
<summary><b>파일이 저장되는 곳</b></summary>

<br>

contextzip은 모든 것을 git 루트의 `.contextzip/` 폴더에 둡니다(`cz config --set-workspace`로 변경 가능):

```text
.contextzip/
├── output/
│   ├── codebase/      codebase.zip + manifest + report   (cz)
│   ├── git-changes/   changes.zip + manifest + report    (--git-changes)
│   ├── prompt/        vibe.zip + manifest + report       (--prompt)
│   └── watch/         debug-context.zip                  (cz watch)
├── snapshots/         numbered copies of what you sent   (cz snapshots)
├── inbox/             drop AI-returned ZIPs here for apply
└── config.json        project config (optional)
```

오래된 출력은 자동으로 정리됩니다. `output/`은 모드별로 최신 ZIP만 남기고, `snapshots/`는 최근 10개 또는 14일 이내 것을 남기며, inbox의 답변이 기다리는 스냅샷은 절대 지우지 않습니다.

</details>

## Python API

contextzip은 라이브러리이기도 합니다. 함수는 CLI처럼 동작하지만 출력하는 대신 일반 Python 객체를 반환하고 예외를 발생시킵니다.

```python
from contextzip import get_files, get_git_changes, create_zip, apply_zip, fetch_remote

collection = get_files(include=["src/"], exclude=["*.log"])   # filtered like the CLI
pkg = create_zip(get_git_changes(), output="/tmp/changes.zip")
print(f"Packed {pkg.file_count} files → {pkg.zip_path}")

repo = fetch_remote("github.com/pallets/click")               # a repository, without cloning it
pkg = create_zip(get_files(repo.project_dir), output=repo.zip_path)
```

모든 예외는 `ContextzipError`를 상속합니다. 전체 시그니처는 [API 레퍼런스](https://www.contextzipcli.com/docs/cli?utm_source=github#python-api)에 있습니다.

## 개인정보와 보안

- **기본적으로 로컬.** 패킹, `apply`, `watch`, 설정 UI는 네트워크 요청을 하지 않습니다.
- **네트워크 사용은 선택 사항입니다.** 다음 경우에만 사용합니다: Gemini 키가 있을 때의 `--prompt`(파일 경로, 크기, 프롬프트, 감지된 스택을 보내며 파일 내용은 보내지 않음), `cz config --smart-search`(Hugging Face에서 모델을 한 번 내려받음), 원격 저장소 패킹(해당 호스트에서 내려받음), `apply --pr`(변경된 파일을 GitHub에 푸시하고 풀 리퀘스트를 엶), `cz update`와 `cz doctor --online`(PyPI에 최신 버전 번호를 물음).
- **텔레메트리 없음.** 아무것도 수집하거나 전송하지 않습니다.
- **비밀 정보는 제외되거나 가려집니다.** [비밀 정보](#비밀-정보)를 참고하세요.

취약점을 발견했다면 [SECURITY.md](https://github.com/akadeepesh/contextzip/blob/main/SECURITY.md)에 따라 비공개로 알려 주세요.

## 지원 플랫폼

| | Windows | macOS | Linux |
|---|---|---|---|
| 패킹, `apply`, 설정 | ✅ | ✅ | ✅ |
| ZIP을 파일로 클립보드에 복사 | ✅ 네이티브 | ✅ Finder 이용 | ✅ X11(XWayland에서도 동작), `wl-copy` 또는 `xclip` |
| `cz watch` | ✅ | ✅ | ✅ |
| 독립 실행 빌드(Python 불필요) | ✅ x64 | ✅ Apple Silicon, Intel | ✅ x64, arm64, glibc 2.35+ |

클립보드를 쓸 수 없으면 contextzip이 ZIP을 선택한 채로 출력 폴더를 열고 이유를 알려 줍니다.

## 기여하기

기여를 환영합니다. 특히 **새 언어와 프레임워크**: `contextzip/stacks.py`에 항목 하나, `PATTERNS` 목록, 테스트 케이스 하나입니다. [CONTRIBUTING.md](https://github.com/akadeepesh/contextzip/blob/main/CONTRIBUTING.md)에 자세히 나와 있습니다. 코드를 쓰기 어렵다면 [기능 요청](https://www.contextzipcli.com/request-feature?utm_source=github)이나 [언어 요청](https://www.contextzipcli.com/request-language?utm_source=github)을 남겨 주세요. 둘 다 👍 순으로 정렬되는 GitHub issue가 됩니다.

```bash
git clone https://github.com/akadeepesh/contextzip
cd contextzip
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e . pytest
python -m pytest
```

contextzip이 시간을 아껴 줬다면 ⭐ 하나가 다른 사람들이 찾는 데 도움이 됩니다.

## 라이선스

[MIT](https://github.com/akadeepesh/contextzip/blob/main/LICENSE) © Deepesh

<p align="center"><sub>
  만든 사람: <a href="https://akadeepesh.com?ref=github">Deepesh Kumar</a>. 팀을 위해 이런 자동화 도구를 만듭니다: <a href="https://akadeepesh.com?ref=github">연락하기</a>.
</sub></p>
