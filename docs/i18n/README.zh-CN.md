<div align="center">

<img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/logo.svg" width="72" height="72" alt="">

# contextzip

### 把整个代码库交给免费的 AI 聊天，再把修改写回项目。

无需付费套餐，无需编程智能体，无需 API 密钥。<br>
一条命令为免费版 ChatGPT、Claude 或 Gemini 打包合适的文件。<br>
另一条命令把 AI 的回复写回你的项目，且不会丢失你自己的修改。

[![PyPI](https://img.shields.io/pypi/v/contextzip?color=3fb950&label=pypi)](https://pypi.org/project/contextzip/)
[![npm](https://img.shields.io/npm/v/@contextzip/cli?color=3fb950&label=npm)](https://www.npmjs.com/package/@contextzip/cli)
[![VS Code](https://img.shields.io/badge/vs%20code-extension-3fb950)](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip)
[![Tests](https://img.shields.io/github/actions/workflow/status/akadeepesh/contextzip/tests.yml?branch=main&label=tests)](https://github.com/akadeepesh/contextzip/actions/workflows/tests.yml)
[![Downloads](https://static.pepy.tech/personalized-badge/contextzip?period=total&units=INTERNATIONAL_SYSTEM&left_color=GREY&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/contextzip)
[![License: MIT](https://img.shields.io/badge/license-MIT-3fb950.svg)](https://github.com/akadeepesh/contextzip/blob/main/LICENSE)
[![akadeepesh/contextzip MCP server](https://glama.ai/mcp/servers/akadeepesh/contextzip/badges/score.svg)](https://glama.ai/mcp/servers/akadeepesh/contextzip)

**[在浏览器中试用](https://www.contextzipcli.com/?utm_source=github)** &nbsp;·&nbsp;
[文档](https://www.contextzipcli.com/docs/getting-started?utm_source=github) &nbsp;·&nbsp;
[CLI 参考](https://github.com/akadeepesh/contextzip/blob/main/CLI.md) &nbsp;·&nbsp;
[更新日志](https://github.com/akadeepesh/contextzip/blob/main/CHANGELOG.md)

🌐 [English](https://github.com/akadeepesh/contextzip/blob/main/README.md) · **简体中文** · [日本語](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ja.md) · [한국어](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ko.md) · [Español](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.es.md) · [Português](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.pt-BR.md) · [Русский](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ru.md)

</div>

> [!NOTE]
> 本文为英文 README 的译文，可能稍有滞后。如有出入，以 [英文版](https://github.com/akadeepesh/contextzip/blob/main/README.md) 为准。命令与终端输出保持英文原样。

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/readme-demo.svg" width="100%" alt="三个步骤。打包：cz 扫描 37,949 个文件，打包其中重要的 62 个。粘贴：在 AI 聊天中附上 ZIP，拿回一个包含修改的 ZIP。应用：cz apply 把修改合并进项目，并保留你自己的编辑。">
</p>

```bash
pip install contextzip      # or: npm i -g @contextzip/cli  ·  brew install akadeepesh/tap/contextzip
cz                          # zip the right files and put the ZIP on your clipboard
cz apply                # write the AI's reply back into your project
```

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/contextzip-demo.gif" width="100%" alt="终端演示：cz 打包一个 Vite + FastAPI 应用中的 10 个文件，排除 2,411 个（node_modules、.git、.env）。AI 回复后，cz apply 写入 3 个文件，并把 backend/main.py 与用户自己的修改合并。">
</p>

<p align="center">
  不想安装任何东西？<a href="https://www.contextzipcli.com/?utm_source=github">把文件夹拖到 contextzipcli.com</a>。打包在浏览器内完成，文件从不上传。<br>
  <a href="https://youtu.be/9FnYfyB3qd8">▶ 72 秒看完整个流程</a>
</p>

---

## 为什么需要它

在网页版 AI 聊天里写代码，每次开头都一样：找出相关文件，手动排除 `node_modules`，压缩，上传。接着是更慢的部分：把 AI 的修改一个文件一个文件地复制回正确的目录，还得祈祷没覆盖掉你在此期间改过的东西。

contextzip 把这两个方向都包了。

| | |
|---|---|
| **了解你的技术栈** | 支持 62 种语言和框架，从 Next.js、Django、Spring Boot 到 .NET、Laravel、Flutter 和 C++。每种都有自己的排除规则，monorepo 会同时套用所有适用的规则。 |
| **滤掉噪音** | 依赖、构建产物、缓存、锁文件、二进制文件，以及 `.gitignore` 中的一切。在本项目的网站仓库中，37,949 个文件里有 37,887 个被排除。 |
| **绝不发送机密** | `.env`、私钥、云凭证和 Terraform 状态文件都会被排除。如果你特意包含 `.env`，会保留键名，而每个值都变成 `[REDACTED]`。 |
| **以文件形式粘贴** | ZIP 作为真实文件放到剪贴板，目录结构完整。在 Claude、ChatGPT 或 Gemini 中按 Ctrl+V 即可附加。 |
| **把修改带回来** | `cz apply` 找到每个返回文件应在的位置，并与你发送时的快照进行三方合并。冲突和被截断的文件会等你决定。 |
| **留在你的机器上** | 没有遥测。打包和应用都不发起任何网络请求。 |

## 与同类工具对比

其他工具把仓库变成一个文本文件给 AI 阅读。contextzip 发送真实文件，而它的主要工作是"回程"。

| | contextzip | [repomix](https://github.com/yamadashy/repomix) | [gitingest](https://github.com/coderamp-labs/gitingest) | [code2prompt](https://github.com/mufeedvh/code2prompt) |
|---|---|---|---|---|
| 输出 | 真实文件的 ZIP | 单个文本文件（XML、Markdown、JSON） | 单个文本摘要 | 单个模板化提示词 |
| 把 AI 的修改应用回来 | **是**，三方合并 | 否 | 否 | 否 |
| 把回复作为 Pull Request 提交到仓库 | **是** | 否 | 否 | 否 |
| 排除哪些内容 | 62 种技术栈的规则，加上 `.gitignore` | 一份默认列表，加上 `.gitignore` | `.gitignore` 和你的模式 | `.gitignore` 和你的 glob |
| 机密 | 排除；若包含则脱敏 | 跳过可疑文件 | 文档未提及 | 文档未提及 |
| 无需克隆的远程仓库 | GitHub、GitLab、Bitbucket | GitHub | GitHub | 文档未提及 |
| 运行环境 | 终端、浏览器、VS Code、MCP | 终端、浏览器、MCP | 终端、浏览器 | 终端、MCP |

如果你只想让 AI *阅读*一个仓库，它们都行，而且单个文本文件能粘贴的地方比 ZIP 更多。repomix 还能把代码压缩成签名，contextzip 目前还不支持。如果你想把 AI 的修改写回代码，那正是 contextzip 的用途。

<sub>其他列的信息来自各项目截至 2026 年 10 月的官方文档。<a href="https://github.com/akadeepesh/contextzip/issues/new/choose">欢迎指正。</a></sub>

## 安装

```bash
pip install contextzip                    # Python 3.9+   (also: pipx install, uv tool install)
npm install -g @contextzip/cli            # no Python needed, any OS
brew install akadeepesh/tap/contextzip    # macOS, Linux
```

每种方式都会安装两个功能相同的命令：`contextzip` 和更短的 `cz`。之后要更新，运行 `contextzip update`。

**Tab 补全：** `cz completions --install` 会为你的 shell（bash、zsh、fish 或 PowerShell）配置补全，两个命令名都支持。打开新终端，`cz ap<Tab>` 会补全为 `cz apply`。如果有问题，`cz doctor` 会检查安装。

<details>
<summary><b>更多安装方式</b>：Scoop、直接下载、VS Code、MCP，或免安装试用</summary>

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

- **直接下载：** 从 [最新发布](https://github.com/akadeepesh/contextzip/releases/latest) 下载压缩包，解压后把 `contextzip` 文件夹加入 PATH。提供 Windows x64、macOS（Apple Silicon 和 Intel）以及 Linux x64/arm64（glibc 2.35 或更新）的构建。
- **VS Code：** 从 [Marketplace 安装 contextzip](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip)，或运行 `code --install-extension contextzip.contextzip`。扩展内置了 CLI。
- **AI 智能体：** `pip install "contextzip[mcp]"`，然后把 `contextzip mcp` 注册为 MCP 服务器（Python 3.10+）。
- **免安装：** [contextzipcli.com](https://www.contextzipcli.com/?utm_source=github)。

</details>

<details>
<summary><b>"<code>cz</code> is not recognized" / "command not found"</b></summary>

<br>

pip 已经装好了 contextzip，但把 `cz` 命令放到了终端不会搜索的目录里。在 Windows 上使用 Microsoft Store 版 Python，或在 macOS 和 Linux 上使用 `pip install --user` 时很常见。Python 本身总是能用的，所以让 contextzip 帮你修好 PATH：

```bash
python -m contextzip setup-path     # macOS / Linux: python3 -m contextzip setup-path
```

在 Windows 上，这会把该目录加入用户 PATH（无需管理员权限）。在 macOS 和 Linux 上，会在 shell 启动文件中添加一行。打开新终端后 `cz` 即可使用。在此之前，`python -m contextzip` 能做 `cz` 能做的一切。如果用 pipx 安装，运行 `pipx ensurepath`；用 uv 安装，运行 `uv tool update-shell`。

</details>

## 快速上手

```bash
cd ~/projects/my-app
cz
```

无需任何参数。contextzip 会识别你的框架，滤掉噪音，写出 `codebase.zip` 并复制到剪贴板：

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

在管道或 CI 中运行，或者使用 `--plain` 时，同样的运行会改为每一步输出一行纯文本。把 ZIP 粘贴到 AI 工具中，提出你的需求，当它返回文件时：

```bash
cz apply
```

最常用的命令：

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

## 把 AI 的修改应用回来

```bash
cz apply              # picks up a ZIP from .contextzip/inbox/
cz apply fix.zip      # or point at one directly
cz apply --dry-run    # preview without writing anything
```

AI 工具返回的 ZIP 千奇百怪：多套了一层目录、相对于某个子目录、被拍平、使用 Windows 路径分隔符。`apply` 依然能把每个文件匹配到项目中正确的位置。

contextzip 生成的每个 ZIP 都会保存为本地**快照**（从不上传）。回复到来时，每个文件会比较三个版本：你发送的、当前磁盘上的、以及返回的。

| 状态 | 含义 | 默认 |
|---|---|---|
| **New** / **Modified** | 新文件，或只有 AI 改过 | 写入 |
| **Merged** | 你和 AI 都改了，但位置不同 | 写入（三方合并） |
| **Unchanged** | 已经一致，包括你已应用过的修改 | 跳过 |
| **Conflict** | 你和 AI 改了同一行或相邻行 | 需要你决定 |
| **Partial** | AI 返回了被删减的文件（`// ... rest unchanged`） | 需要你决定 |
| **Moved** | AI 移动或重命名了文件 | 写到新路径；除非你另有指示，旧文件保留 |
| **Drifted** / **Deleted** / **Untracked** / **Ambiguous** / **Delete requested** | 没有你的确认无法安全应用 | 需要你决定 |

需要决定时，你可以选择：先应用安全的修改、在浏览器中并排审阅（`--review`）、在 VS Code 的合并编辑器中解决（`--editor`），或全部应用。行尾差异永远不算修改，已脱敏的机密永远不会被占位符覆盖，文件只有在你明确同意后才会被删除。

每个 ZIP 还附带一份简短的 `CONTEXTZIP.md`，告诉 AI 如何回复才能干净地应用：完整文件、相同路径、列出移动和删除。

## 机密

无论技术栈如何，机密文件在每个项目中都会被排除：`.env` 和 `.env.*`、`*.pem`、`*.key`、keystore、SSH 私钥、`.npmrc`、`.netrc`、云凭证文件、kubeconfig 和 Terraform 状态。

当 AI 需要知道有哪些配置项时，可以特意包含该文件。键名和注释会保留，值不会：

```bash
# .env on disk                          # .env in the ZIP
DATABASE_URL=postgres://u:pw@db/app     DATABASE_URL=[REDACTED]
export API_KEY="sk-live-…"  # prod      export API_KEY="[REDACTED]"  # prod
```

Spring Boot 的 `application.properties` 和 `application.yml` 总是以同样方式脱敏，因为 AI 需要这些配置，而它们又经常包含真实密码：

```bash
# application.properties on disk                       # in the ZIP
spring.datasource.url=jdbc:postgresql://app:pw@db/app   spring.datasource.url=jdbc:postgresql://app:[REDACTED]@db/app
spring.datasource.password=hunter2                      spring.datasource.password=[REDACTED]
jwt.secret=${JWT_SECRET:dev-secret}                     jwt.secret=${JWT_SECRET:[REDACTED]}
```

文件返回时，`apply` 会保留你的真实值。设置 `limits.redact_secrets: true` 还会屏蔽普通文件中硬编码的 API 密钥、令牌和私钥块。分享敏感项目之前，`cz --dry-run --verbose` 会准确显示哪些内容会被打包。

## 技术栈

contextzip 通过标记文件（`package.json`、`pyproject.toml`、`pom.xml`、`*.csproj`、`composer.json`、`pubspec.yaml`、`Cargo.toml`、`go.mod`）及其中列出的依赖来识别技术栈。它会向下查看几层并读取 workspace 文件，因此一个前端是 React、后端是 Spring Boot 的 monorepo 会同时获得两套规则。没有项目文件的脚本目录则按文件类型识别。

| 生态 | 识别的框架 | 排除内容示例 |
|---|---|---|
| **JavaScript / TypeScript** | Next.js, Nuxt, SvelteKit, Astro, Remix, Gatsby, Angular, Vue, Svelte, Vite, NestJS, Expo, React Native, Electron, Tauri, Bun, Deno | `node_modules/`、`.next/`、`.nuxt/`、`.svelte-kit/`、`dist/`、`coverage/`、锁文件、`*.min.js` |
| **Python** | Django, FastAPI, Flask, Jupyter | `__pycache__/`、`.venv/`、`*.pyc`、`.pytest_cache/`、`*.egg-info/`、模型权重 |
| **Java / Kotlin / Scala / Clojure** | Spring Boot, Android | `target/`、`build/`、`.gradle/`、`*.class`、`*.jar`、构建 wrapper、IDE 文件 |
| **C# / .NET** | Unity | `bin/`、`obj/`、`.vs/`、`*.nupkg`；Unity：`Library/`、`*.meta`、场景和预制体 |
| **PHP** | Laravel, Symfony, WordPress | `vendor/`、`composer.lock`、`storage/framework/`、`var/`、WordPress 核心和 `wp-config.php` |
| **Swift / Dart** | Xcode, SwiftPM, CocoaPods, Flutter | `.build/`、`DerivedData/`、`Pods/`、`*.pbxproj`、`.dart_tool/`、`*.g.dart` |
| **C / C++** | CMake, Meson, Autotools, MSBuild, Bazel | `build/`、`cmake-build-*/`、`CMakeCache.txt`、`*.o`、`*.obj`、`bazel-*/` |
| **Rust, Go, Zig, Nim** | | `target/`、`Cargo.lock`、`vendor/`、`go.sum`、`zig-out/` |
| **Ruby** | Rails, Jekyll | `vendor/bundle/`、`tmp/`、`log/`、`storage/`、`_site/` |
| **Elixir / Erlang** | Phoenix | `_build/`、`deps/`、`mix.lock`、`*.beam` |
| **Haskell, OCaml, R, Julia, Lua, Perl** | | `dist-newstyle/`、`_build/`、`renv/library/`、`Manifest.toml` |
| **其他** | Terraform, Foundry, Hardhat, Godot, Unreal Engine, Hugo | `*.tfvars`、`.terraform.lock.hcl`、`out/`、`artifacts/`、`.godot/`、`Intermediate/` |

`cz stacks` 列出全部 62 种，`cz stacks laravel` 显示某一种排除的所有内容。没有你用的？[提出请求](https://www.contextzipcli.com/request-language?utm_source=github)，或者 [自己添加](https://github.com/akadeepesh/contextzip/blob/main/CONTRIBUTING.md#adding-a-new-language-or-framework)：一条表项加一个测试用例。

## 更多用法

### 在浏览器中

[contextzipcli.com](https://www.contextzipcli.com/?utm_source=github) 在页面中运行与 CLI 相同的代码。

- **拖入文件夹**，就在本地完成打包。你的文件从不离开你的电脑。
- **粘贴仓库链接**，即可打包公开仓库。快捷方式：在仓库 URL 前加上 `contextzipcli.com/`，例如 `contextzipcli.com/github.com/user/repo`。
- **应用 AI 的回复**到你的文件夹（Chrome 和 Edge）：选择文件夹和 ZIP，审阅计划，安全的修改会自动写入。

### 无需克隆的仓库

```bash
cz github.com/pallets/click
cz https://github.com/pallets/click/tree/main/src     # one branch, one folder
cz gh:you/private-repo --ref dev
cz gitlab.com/group/project                           # or gl:group/project
cz bitbucket.org/team/repo                            # or bb:team/repo
```

contextzip 通过托管平台的 API 下载一个提交，并像其他项目一样打包。私有仓库使用 `GITHUB_TOKEN`（或你的 `gh` 登录）、`GITLAB_TOKEN` 或 `BITBUCKET_TOKEN`；令牌只会发送给它对应的平台。对于 GitHub 仓库，`cz apply reply.zip --pr` 会提交 AI 的修改并**打开一个 Pull Request**，如果你没有推送权限会先 fork。

### VS Code 扩展

[VS Code 版 contextzip](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip) 内置 CLI，无需 Python 即可使用。在资源管理器的右键菜单中可以打包整个项目、选中内容、git 修改或 GitHub 仓库。当 AI 返回的 ZIP 出现在下载目录中时，扩展会提示应用它：每个文件的状态显示在 **AI Changes** 视图中，安全的修改一步应用，冲突会在三方合并编辑器中打开。

### 面向 AI 智能体的 MCP 服务器

```bash
pip install "contextzip[mcp]"      # Python 3.10+
```

```json
{"mcpServers": {"contextzip": {"command": "contextzip", "args": ["mcp"]}}}
```

之后智能体可以打包项目或仓库、预览并应用回复、列出快照以及打开 Pull Request。所有工具见 [CLI.md](https://github.com/akadeepesh/contextzip/blob/main/CLI.md#contextzip-mcp)。

### 为任务挑选文件

```bash
cz --prompt "add rate limiting to the login endpoint"
```

描述任务，contextzip 会在你的文件中搜索其中的词，并打包最匹配的文件，最多 10 个。搜索在你的电脑上进行，不需要 API 密钥，也不发送任何内容。ZIP 中还会附带一份描述任务的 `prompt.txt`，用 `--dry-run` 可以查看会选中哪些文件以及原因。

默认按词匹配，所以请使用代码里的词："rate limit the login view" 比 "stop people guessing passwords" 效果更好。如果想同时按含义查找文件（例如用 "sign in" 找到 `authenticate`），请开启智能搜索：

```bash
cz config --smart-search      # 只需下载一次 32 MB，之后可离线使用
```

智能搜索同样在你的电脑上运行。用 pip 安装时还需要 numpy：`pip install "contextzip[search]"`。

如果你设置了 Gemini API 密钥，则由 [Gemini](https://ai.google.dev/) 来挑选文件。它只会收到文件的**路径和大小**、你的提示词以及检测到的技术栈，从不会收到文件内容。在 `"ai"` 中设置 `"provider": "local"` 可始终在本机搜索。

### 手动选择文件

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

终端中的全屏文件树：用空格键（或鼠标）勾选文件和文件夹，用 `/` 过滤，并实时查看 token 总数和模型容量占比。按 Enter 打包所勾选的内容；按 `w` 保存为项目默认值。勾选文件夹不会带入被规则或 `.gitignore` 排除的内容（`node_modules/`、`.env`）；直接勾选这类文件才会包含它，而且机密文件仍会被脱敏。不带参数的 `cz include` 和 `cz exclude` 也会打开它。

或者在浏览器标签页中设置包含/排除：

```bash
cz config --ui
```

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/config-ui.png" width="820" alt="配置界面：一个面板提示该 ZIP 中有 4.4 MB 可能不是代码，并建议排除大文件、PDF、数据库文件等；下方是带有每个文件夹文件数和大小的项目复选框树。">
</p>

这是一个本地浏览器标签页，你可以勾选要放入 ZIP 的内容。它会显示每个文件夹的大小，指出可能不是代码的内容，并把你的选择保存到 `.contextzip/config.json`。服务器只绑定 `127.0.0.1`，需要一次性会话令牌，用完后自动关闭。

### 出错的那一刻就打包

```bash
cz watch -- npm run dev
```

contextzip 运行你的命令并监视其输出。一旦出现堆栈跟踪（可识别 Python、Node.js 和 Java/Kotlin 错误），按 `D` 即可得到一个 ZIP，其中包含错误信息、现成的提示词以及堆栈中提到的源文件。

## 命令参考

| 命令 | 作用 |
|---|---|
| `cz` | 识别技术栈，滤掉噪音并打包项目 |
| `cz pick` | 在终端文件树中选择文件，实时显示 token 总数 |
| `cz include PATH…` | **只**打包这些路径 |
| `cz exclude PATTERN…` | 打包**除**这些模式之外的一切 |
| `cz --git-changes` | 只打包已修改、已暂存和未跟踪的文件 |
| `cz --prompt "task"` | 只打包任务需要的文件 |
| `cz tokens [PATH…]` | 显示 token 分布，以及是否能放进 Claude、ChatGPT 和 Gemini |
| `cz github.com/user/repo` | 无需克隆即可打包 GitHub、GitLab 或 Bitbucket 仓库 |
| `cz apply [ZIP]` | 安全地把 AI 返回的 ZIP 写回项目 |
| `cz apply ZIP --pr` | 把 AI 对 GitHub 仓库的回复作为 Pull Request 提交 |
| `cz snapshots` | 列出你发送过的内容，以便回复能与之合并 |
| `cz init` | 初始化项目：查看会打包什么并保存默认值 |
| `cz stacks` | 列出 contextzip 识别的语言和框架 |
| `cz doctor` | 检查在本机上是否一切正常 |
| `cz completions --install` | 为 bash、zsh、fish 或 PowerShell 配置 Tab 补全 |
| `cz watch -- COMMAND` | 运行命令，出错时打包调试上下文 |
| `cz config …` | 智能搜索、工作区位置、可选的 Gemini 密钥和可视化配置界面 |
| `cz mcp` | 运行面向 AI 智能体的 MCP 服务器 |
| `cz update` | 更新到最新版本 |
| `cz setup-path` | 当 pip 没有把 `cz` 加入 PATH 时修复它 |

<details>
<summary><b>运行参数</b>（适用于 <code>cz</code>、<code>include</code> 和 <code>exclude</code>）</summary>

<br>

| 参数 | 简写 | 说明 |
|---|---|---|
| `--include PATH` | `-i` | 只包含这些路径下的文件。指定一个被排除的路径（如 `.env`）会把它带回来。可重复。 |
| `--exclude PATTERN` | `-e` | 额外的排除模式（gitignore 语法）。可重复。 |
| `--prompt TEXT` | `-p` | 只打包该任务需要的文件。 |
| `--git-changes` | | 只包含 git 报告为已修改的文件。 |
| `--dry-run` | `-n` | 显示会包含哪些内容，但不创建 ZIP。 |
| `--output FILE` | `-o` | 把 ZIP 写到这个确切路径。 |
| `--no-clipboard` | | 不把 ZIP 复制到剪贴板。 |
| `--no-gitignore` | | 忽略 `.gitignore`，只使用内置规则。 |
| `--verbose` | `-v` | 列出每个被包含和被排除的文件。 |
| `--here` | | 只打包当前所在的文件夹。 |
| `--from REPO` | | 打包远程仓库（或直接把仓库放在最前面：`cz github.com/user/repo`）。 |
| `--ref REF` | | `--from` 使用的分支、标签或提交。 |
| `--max-tokens N` | | token 预算（`150k`、`1.5m`）。超出时什么都不写。 |
| `--trim` | | 配合预算使用：依次排除生成文件、数据、测试和文档，直到放得下。 |
| `--for MODEL` | | 显示 ZIP 是否能放进该模型：`claude`、`chatgpt` 或 `gemini`。可重复。默认：全部。 |
| `--plain` | | 每步一行，无进度条和颜色。输出被管道传递时也是这种格式。 |
| `--json` | | 输出一个 JSON 对象而非终端输出，供编辑器和脚本使用。 |

</details>

每个命令都支持 `-h`。所有子命令的全部参数见 **[CLI.md](https://github.com/akadeepesh/contextzip/blob/main/CLI.md)** 或 [在线参考](https://www.contextzipcli.com/docs/cli?utm_source=github)。

## 配置

两个配置文件都是可选的。项目级设置位于 `.contextzip/config.json`；可以手动编辑，也可以用 `cz config --ui`。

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

`.contextzip/` 默认被 git 忽略。要与团队共享这些设置，请显式提交该文件：`git add -f .contextzip/config.json`。你的 Gemini API 密钥和个人默认值存放在项目之外（`~/.config/contextzip/` 或 `%APPDATA%\contextzip\`），因此永远不会被提交。完整指南见 [contextzipcli.com/docs/configuration](https://www.contextzipcli.com/docs/configuration?utm_source=github)。

### 规则优先级

当规则冲突时，更具体的来源优先：

1. **你输入的命令。** `exclude` / `--exclude` 总是排除文件。`include` / `--include` 限定本次范围，你点名的文件或文件夹即使是 `.env`、在 `.gitignore` 中或被配置排除，也会被包含。
2. **项目配置：** 先 `always_include`，后 `always_exclude`。
3. **你的 `.gitignore`。** 其中的 `!pattern` 可以找回内置规则会排除的文件，例如 `!.env.example`。
4. **检测到的技术栈的内置规则。**

包含文件夹是限定范围，而不是覆盖规则：`cz include src/` 仍会排除 `src/.env` 以及 `src/` 中被 `.gitignore` 忽略的内容。要包含它，请直接点名该文件。无论通过哪种途径进入 ZIP 的机密文件，其值都会被脱敏。

<details>
<summary><b>始终排除的内容</b></summary>

<br>

以下规则适用于**所有**项目，无论技术栈，在 `--git-changes` 模式下同样适用：

- **机密与凭证：** `.env`、`.env.*`、`*.pem`、`*.key`、`*.p12`、`*.pfx`、`*.jks`、`*.keystore`、`*.ppk`、SSH 私钥（`id_rsa`、`id_ed25519` 等）、`.npmrc`、`.netrc`、`.pypirc`、`.pgpass`、Docker 认证配置、`.aws/credentials`、服务账号和 `*credentials*.json` 文件、kubeconfig
- **基础设施状态：** `*.tfstate`、`.terraform/`
- **版本控制与编辑器：** `.git/`、`.svn/`、`.hg/`、`.vscode/`、`.idea/`、交换文件、`.DS_Store`
- **日志、缓存与临时文件：** `*.log`、`logs/`、`.cache/`、`tmp/`、`*.tmp`、`*.bak`
- **二进制与媒体：** 可执行文件、共享库、图片、视频、音频、字体和压缩包
- **项目样板文件：** `CHANGELOG`、`LICENSE`、`CONTRIBUTING`、`SECURITY.md`、`CODE_OF_CONDUCT.md`、GitHub issue/PR 模板

要找回其中某个，可以用 `cz include .env` 点名，在 `always_include` 中列出，在 `cz config --ui` 中勾选，或在 `.gitignore` 中取消忽略（`!.env.example`）。

</details>

<details>
<summary><b>文件存放位置</b></summary>

<br>

contextzip 把所有内容放在 git 根目录下的 `.contextzip/` 文件夹中（可用 `cz config --set-workspace` 修改）：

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

旧的输出会自动清理：`output/` 每种模式只保留最新的 ZIP，`snapshots/` 保留最新的 10 个或 14 天内的快照，收件箱中的回复仍在等待的快照永远不会删除。

</details>

## Python API

contextzip 也是一个库。这些函数的行为与 CLI 一致，但返回普通的 Python 对象，并通过抛出异常而不是打印来报告错误。

```python
from contextzip import get_files, get_git_changes, create_zip, apply_zip, fetch_remote

collection = get_files(include=["src/"], exclude=["*.log"])   # filtered like the CLI
pkg = create_zip(get_git_changes(), output="/tmp/changes.zip")
print(f"Packed {pkg.file_count} files → {pkg.zip_path}")

repo = fetch_remote("github.com/pallets/click")               # a repository, without cloning it
pkg = create_zip(get_files(repo.project_dir), output=repo.zip_path)
```

所有异常都继承自 `ContextzipError`。完整签名见 [API 参考](https://www.contextzipcli.com/docs/cli?utm_source=github#python-api)。

## 隐私与安全

- **默认本地运行。** 打包、`apply`、`watch` 和配置界面从不发起网络请求。
- **网络使用需主动开启。** 只有以下功能会用到：设置了 Gemini 密钥时的 `--prompt`（发送文件路径、大小、你的提示词和检测到的技术栈，从不发送文件内容）、`cz config --smart-search`（从 Hugging Face 下载一次模型）、打包远程仓库（从其平台下载）、`apply --pr`（把修改过的文件推送到 GitHub 并打开 Pull Request），以及 `cz update` 和 `cz doctor --online`（向 PyPI 查询最新版本号）。
- **没有遥测。** 不收集、不回传任何数据。
- **机密会被排除或脱敏。** 见 [机密](#机密)。

发现漏洞？请按照 [SECURITY.md](https://github.com/akadeepesh/contextzip/blob/main/SECURITY.md) 私下报告。

## 平台支持

| | Windows | macOS | Linux |
|---|---|---|---|
| 打包、`apply`、配置 | ✅ | ✅ | ✅ |
| 以文件形式把 ZIP 复制到剪贴板 | ✅ 原生 | ✅ 通过 Finder | ✅ X11（在 XWayland 下可用）、`wl-copy` 或 `xclip` |
| `cz watch` | ✅ | ✅ | ✅ |
| 独立构建（无需 Python） | ✅ x64 | ✅ Apple Silicon 和 Intel | ✅ x64 和 arm64，glibc 2.35+ |

如果无法使用剪贴板，contextzip 会打开输出文件夹并选中 ZIP，同时告诉你原因。

## 参与贡献

欢迎贡献，尤其是**新的语言和框架**：在 `contextzip/stacks.py` 中加一条记录、一个 `PATTERNS` 列表和一个测试用例。[CONTRIBUTING.md](https://github.com/akadeepesh/contextzip/blob/main/CONTRIBUTING.md) 有详细说明。不想写代码？[提出功能请求](https://www.contextzipcli.com/request-feature?utm_source=github) 或 [请求支持你的语言](https://www.contextzipcli.com/request-language?utm_source=github)；两者都会成为按 👍 排序的 GitHub issue。

```bash
git clone https://github.com/akadeepesh/contextzip
cd contextzip
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e . pytest
python -m pytest
```

如果 contextzip 帮你节省了时间，点个 ⭐ 能让更多人发现它。

## 许可证

[MIT](https://github.com/akadeepesh/contextzip/blob/main/LICENSE) © Deepesh

<p align="center"><sub>
  由 <a href="https://akadeepesh.com?ref=github">Deepesh Kumar</a> 构建。我为团队打造这样的自动化工具：<a href="https://akadeepesh.com?ref=github">联系我</a>。
</sub></p>
