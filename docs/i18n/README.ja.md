<div align="center">

<img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/logo.svg" width="72" height="72" alt="">

# contextzip

### コードベースまるごと無料の AI チャットへ。変更はプロジェクトに書き戻す。

有料プランも、コーディングエージェントも、API キーも不要。<br>
1 つのコマンドで、無料版の ChatGPT・Claude・Gemini 向けに必要なファイルだけを ZIP に。<br>
もう 1 つのコマンドで、AI の返答を自分の編集を失わずにプロジェクトへ書き戻します。

[![PyPI](https://img.shields.io/pypi/v/contextzip?color=3fb950&label=pypi)](https://pypi.org/project/contextzip/)
[![npm](https://img.shields.io/npm/v/@contextzip/cli?color=3fb950&label=npm)](https://www.npmjs.com/package/@contextzip/cli)
[![VS Code](https://img.shields.io/badge/vs%20code-extension-3fb950)](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip)
[![Tests](https://img.shields.io/github/actions/workflow/status/akadeepesh/contextzip/tests.yml?branch=main&label=tests)](https://github.com/akadeepesh/contextzip/actions/workflows/tests.yml)
[![Downloads](https://static.pepy.tech/personalized-badge/contextzip?period=total&units=INTERNATIONAL_SYSTEM&left_color=GREY&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/contextzip)
[![License: MIT](https://img.shields.io/badge/license-MIT-3fb950.svg)](https://github.com/akadeepesh/contextzip/blob/main/LICENSE)
[![akadeepesh/contextzip MCP server](https://glama.ai/mcp/servers/akadeepesh/contextzip/badges/score.svg)](https://glama.ai/mcp/servers/akadeepesh/contextzip)

**[ブラウザで試す](https://www.contextzipcli.com/?utm_source=github)** &nbsp;·&nbsp;
[ドキュメント](https://www.contextzipcli.com/docs/getting-started?utm_source=github) &nbsp;·&nbsp;
[CLI リファレンス](https://github.com/akadeepesh/contextzip/blob/main/CLI.md) &nbsp;·&nbsp;
[変更履歴](https://github.com/akadeepesh/contextzip/blob/main/CHANGELOG.md)

🌐 [English](https://github.com/akadeepesh/contextzip/blob/main/README.md) · [简体中文](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.zh-CN.md) · **日本語** · [한국어](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ko.md) · [Español](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.es.md) · [Português](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.pt-BR.md) · [Русский](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ru.md)

</div>

> [!NOTE]
> これは英語版 README の翻訳で、最新の内容に追いついていない場合があります。食い違いがあれば [英語版](https://github.com/akadeepesh/contextzip/blob/main/README.md) が正です。コマンドとターミナル出力は英語のままです。

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/readme-demo.svg" width="100%" alt="3 つのステップ。パック：cz が 37,949 ファイルをスキャンし、重要な 62 ファイルをまとめる。貼り付け：AI チャットに ZIP を添付し、変更の ZIP を受け取る。適用：cz apply が変更をプロジェクトにマージし、自分の編集も残す。">
</p>

```bash
pip install contextzip      # or: npm i -g @contextzip/cli  ·  brew install akadeepesh/tap/contextzip
cz                          # zip the right files and put the ZIP on your clipboard
cz apply                # write the AI's reply back into your project
```

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/contextzip-demo.gif" width="100%" alt="ターミナルのデモ：cz が Vite + FastAPI アプリの 10 ファイルをパックし、2,411 ファイル（node_modules、.git、.env）を除外。AI の返答後、cz apply が 3 ファイルを書き込み、backend/main.py をユーザー自身の編集とマージする。">
</p>

<p align="center">
  インストールしたくない？<a href="https://www.contextzipcli.com/?utm_source=github">contextzipcli.com にフォルダをドロップ</a>。パックはブラウザ内で行われ、アップロードは一切されません。<br>
  <a href="https://youtu.be/9FnYfyB3qd8">▶ 全体の流れを 72 秒で見る</a>
</p>

---

## なぜ必要か

Web の AI チャットでのコーディングは、毎回同じ作業から始まります。関係するファイルを探し、`node_modules` を手で外し、ZIP にしてアップロード。そのあとが遅い部分です。AI の修正をファイルごとに正しいフォルダへコピーし直し、その間に自分が変更したものを上書きしていないことを祈る。

contextzip はその往復の両方を引き受けます。

| | |
|---|---|
| **スタックを理解する** | Next.js、Django、Spring Boot から .NET、Laravel、Flutter、C++ まで 62 の言語とフレームワークに対応。それぞれに除外ルールがあり、モノレポには該当するすべてのルールが適用されます。 |
| **ノイズを除外する** | 依存関係、ビルド成果物、キャッシュ、ロックファイル、バイナリ、そして `.gitignore` にあるものすべて。このプロジェクトの Web サイトのリポジトリでは 37,949 ファイル中 37,887 ファイルが除外されます。 |
| **シークレットは送らない** | `.env`、秘密鍵、クラウドの認証情報、Terraform の state は除外されます。あえて `.env` を含めると、キーは残り、値はすべて `[REDACTED]` になります。 |
| **ファイルとして貼り付け** | ZIP はフォルダ構成を保った本物のファイルとしてクリップボードに入ります。Claude、ChatGPT、Gemini で Ctrl+V すれば添付されます。 |
| **変更を持ち帰る** | `cz apply` は返ってきた各ファイルの置き場所を見つけ、送ったときのスナップショットと 3-way マージします。コンフリクトや途中で切れたファイルは、あなたの判断を待ちます。 |
| **手元のマシンで完結** | テレメトリなし。パックと適用はネットワークリクエストを一切行いません。 |

## 他ツールとの比較

他のツールはリポジトリを AI が読むための 1 つのテキストファイルにします。contextzip は本物のファイルを送り、主な役割は「戻り」の方です。

| | contextzip | [repomix](https://github.com/yamadashy/repomix) | [gitingest](https://github.com/coderamp-labs/gitingest) | [code2prompt](https://github.com/mufeedvh/code2prompt) |
|---|---|---|---|---|
| 出力 | 実ファイルの ZIP | 1 つのテキストファイル（XML、Markdown、JSON） | 1 つのテキストダイジェスト | テンプレート化された 1 つのプロンプト |
| AI の変更を適用し戻す | **はい**、3-way マージ | いいえ | いいえ | いいえ |
| 返答をプルリクエストとしてリポジトリへ | **はい** | いいえ | いいえ | いいえ |
| 除外するもの | 62 スタックのルール＋`.gitignore` | 既定リスト 1 つ＋`.gitignore` | `.gitignore` と指定パターン | `.gitignore` と指定 glob |
| シークレット | 除外、含めた場合はマスク | 疑わしいファイルをスキップ | ドキュメントに記載なし | ドキュメントに記載なし |
| クローン不要のリモートリポジトリ | GitHub、GitLab、Bitbucket | GitHub | GitHub | ドキュメントに記載なし |
| 実行環境 | ターミナル、ブラウザ、VS Code、MCP | ターミナル、ブラウザ、MCP | ターミナル、ブラウザ | ターミナル、MCP |

AI にリポジトリを*読ませる*だけなら、どれでも構いません。1 つのテキストファイルの方が ZIP より貼り付けられる場所も多いです。repomix はコードをシグネチャだけに圧縮することもでき、これは contextzip にはまだできません。AI の修正を自分のコードに戻したいなら、それが contextzip の用途です。

<sub>他の列は 2026 年 10 月時点の各プロジェクトのドキュメントに基づきます。<a href="https://github.com/akadeepesh/contextzip/issues/new/choose">訂正を歓迎します。</a></sub>

## インストール

```bash
pip install contextzip                    # Python 3.9+   (also: pipx install, uv tool install)
npm install -g @contextzip/cli            # no Python needed, any OS
brew install akadeepesh/tap/contextzip    # macOS, Linux
```

どの方法でも、同じ働きをする 2 つのコマンド `contextzip` と短い `cz` がインストールされます。後で更新するには `contextzip update` を実行します。

**タブ補完：** `cz completions --install` で、使っているシェル（bash、zsh、fish、PowerShell）に両方のコマンド名の補完を設定します。新しいターミナルを開くと `cz ap<Tab>` が `cz apply` に補完されます。うまく動かないときは `cz doctor` がインストールを確認します。

<details>
<summary><b>その他のインストール方法</b>：Scoop、直接ダウンロード、VS Code、MCP、インストールせずに試す</summary>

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

- **直接ダウンロード：** [最新リリース](https://github.com/akadeepesh/contextzip/releases/latest) からアーカイブを取得して展開し、`contextzip` フォルダを PATH に追加します。Windows x64、macOS（Apple Silicon と Intel）、Linux x64/arm64（glibc 2.35 以降）のビルドがあります。
- **VS Code：** [Marketplace から contextzip をインストール](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip) するか、`code --install-extension contextzip.contextzip` を実行します。CLI が同梱されています。
- **AI エージェント：** `pip install "contextzip[mcp]"` を実行し、`contextzip mcp` を MCP サーバーとして登録します（Python 3.10+）。
- **インストール不要：** [contextzipcli.com](https://www.contextzipcli.com/?utm_source=github)。

</details>

<details>
<summary><b>"<code>cz</code> is not recognized" / "command not found"</b></summary>

<br>

pip は contextzip をインストールしましたが、`cz` コマンドをターミナルが検索しないフォルダに置いてしまいました。Windows の Microsoft Store 版 Python や、macOS・Linux での `pip install --user` でよく起きます。Python 自体は常に使えるので、contextzip に PATH を直させましょう：

```bash
python -m contextzip setup-path     # macOS / Linux: python3 -m contextzip setup-path
```

Windows ではそのフォルダをユーザーの PATH に追加します（管理者権限不要）。macOS と Linux ではシェルの起動ファイルに 1 行追加します。新しいターミナルを開けば `cz` が使えます。それまでは `python -m contextzip` で `cz` と同じことがすべてできます。pipx でインストールした場合は `pipx ensurepath`、uv の場合は `uv tool update-shell` を実行してください。

</details>

## クイックスタート

```bash
cd ~/projects/my-app
cz
```

フラグは不要です。contextzip がフレームワークを検出し、ノイズを除外して `codebase.zip` を書き出し、クリップボードにコピーします：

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

パイプや CI 内、または `--plain` 指定時は、同じ実行がステップごとに 1 行のプレーンな出力になります。ZIP を AI ツールに貼り付けて依頼し、ファイルが返ってきたら：

```bash
cz apply
```

よく使うコマンド：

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

## AI の変更を適用し戻す

```bash
cz apply              # picks up a ZIP from .contextzip/inbox/
cz apply fix.zip      # or point at one directly
cz apply --dry-run    # preview without writing anything
```

AI ツールが返す ZIP の形はさまざまです。余計なフォルダに包まれていたり、サブフォルダ基準だったり、フラットになっていたり、Windows の区切り文字だったり。それでも `apply` は各ファイルをプロジェクト内の正しい場所に対応づけます。

contextzip が作る ZIP はすべてローカルの**スナップショット**として保存されます（アップロードはされません）。返答が来ると、各ファイルの 3 つのバージョンを比較します。送ったもの、今ディスクにあるもの、返ってきたものです。

| 状態 | 意味 | 既定の動作 |
|---|---|---|
| **New** / **Modified** | 新規ファイル、または AI だけが変更 | 書き込む |
| **Merged** | 双方が別の箇所を変更 | 書き込む（3-way マージ） |
| **Unchanged** | すでに一致（適用済みの変更を含む） | スキップ |
| **Conflict** | 双方が同じ行または隣接行を変更 | 判断が必要 |
| **Partial** | AI が省略したファイルを返した（`// ... rest unchanged`） | 判断が必要 |
| **Moved** | AI が移動または名前を変更 | 新しいパスに書き込む。指示がなければ古いファイルは残す |
| **Drifted** / **Deleted** / **Untracked** / **Ambiguous** / **Delete requested** | あなたなしでは安全に適用できない | 判断が必要 |

判断が必要なときは選べます。安全な変更を先に適用する、ブラウザで左右に並べてレビューする（`--review`）、VS Code のマージエディタで解決する（`--editor`）、すべて適用する。改行コードの違いは変更とみなされず、マスクされたシークレットがプレースホルダーで上書きされることはなく、ファイルが削除されるのはあなたが明示的に許可したときだけです。

各 ZIP には短い `CONTEXTZIP.md` も入っており、きれいに適用できる返し方を AI に伝えます。完全なファイル、同じパス、移動と削除の一覧です。

## シークレット

スタックに関係なく、シークレットファイルはすべてのプロジェクトで除外されます：`.env` と `.env.*`、`*.pem`、`*.key`、キーストア、SSH 秘密鍵、`.npmrc`、`.netrc`、クラウド認証ファイル、kubeconfig、Terraform の state。

どの設定項目があるかを AI に見せたいときは、そのファイルをあえて含めます。キーとコメントは残り、値は残りません：

```bash
# .env on disk                          # .env in the ZIP
DATABASE_URL=postgres://u:pw@db/app     DATABASE_URL=[REDACTED]
export API_KEY="sk-live-…"  # prod      export API_KEY="[REDACTED]"  # prod
```

Spring Boot の `application.properties` と `application.yml` は常に同じ方法でマスクされます。AI に必要な設定であり、かつ本物のパスワードがよく含まれているからです：

```bash
# application.properties on disk                       # in the ZIP
spring.datasource.url=jdbc:postgresql://app:pw@db/app   spring.datasource.url=jdbc:postgresql://app:[REDACTED]@db/app
spring.datasource.password=hunter2                      spring.datasource.password=[REDACTED]
jwt.secret=${JWT_SECRET:dev-secret}                     jwt.secret=${JWT_SECRET:[REDACTED]}
```

ファイルが戻ってきたとき、`apply` は本物の値を保持します。`limits.redact_secrets: true` を設定すると、通常のファイルにハードコードされた API キー、トークン、秘密鍵ブロックもマスクします。機密性の高いプロジェクトを共有する前に、`cz --dry-run --verbose` で何が入るかを正確に確認できます。

## スタック

contextzip はマーカーファイル（`package.json`、`pyproject.toml`、`pom.xml`、`*.csproj`、`composer.json`、`pubspec.yaml`、`Cargo.toml`、`go.mod`）とそこに書かれた依存関係からスタックを判別します。数階層下まで調べ、ワークスペースファイルも読むので、React のフロントエンドと Spring Boot のバックエンドを持つモノレポには両方のルールが適用されます。プロジェクトファイルのないスクリプトのフォルダは、ファイルの種類で判別されます。

| エコシステム | 認識するフレームワーク | 除外されるものの例 |
|---|---|---|
| **JavaScript / TypeScript** | Next.js, Nuxt, SvelteKit, Astro, Remix, Gatsby, Angular, Vue, Svelte, Vite, NestJS, Expo, React Native, Electron, Tauri, Bun, Deno | `node_modules/`、`.next/`、`.nuxt/`、`.svelte-kit/`、`dist/`、`coverage/`、ロックファイル、`*.min.js` |
| **Python** | Django, FastAPI, Flask, Jupyter | `__pycache__/`、`.venv/`、`*.pyc`、`.pytest_cache/`、`*.egg-info/`、モデルの重み |
| **Java / Kotlin / Scala / Clojure** | Spring Boot, Android | `target/`、`build/`、`.gradle/`、`*.class`、`*.jar`、ビルドラッパー、IDE ファイル |
| **C# / .NET** | Unity | `bin/`、`obj/`、`.vs/`、`*.nupkg`。Unity：`Library/`、`*.meta`、シーンとプレハブ |
| **PHP** | Laravel, Symfony, WordPress | `vendor/`、`composer.lock`、`storage/framework/`、`var/`、WordPress コアと `wp-config.php` |
| **Swift / Dart** | Xcode, SwiftPM, CocoaPods, Flutter | `.build/`、`DerivedData/`、`Pods/`、`*.pbxproj`、`.dart_tool/`、`*.g.dart` |
| **C / C++** | CMake, Meson, Autotools, MSBuild, Bazel | `build/`、`cmake-build-*/`、`CMakeCache.txt`、`*.o`、`*.obj`、`bazel-*/` |
| **Rust, Go, Zig, Nim** | | `target/`、`Cargo.lock`、`vendor/`、`go.sum`、`zig-out/` |
| **Ruby** | Rails, Jekyll | `vendor/bundle/`、`tmp/`、`log/`、`storage/`、`_site/` |
| **Elixir / Erlang** | Phoenix | `_build/`、`deps/`、`mix.lock`、`*.beam` |
| **Haskell, OCaml, R, Julia, Lua, Perl** | | `dist-newstyle/`、`_build/`、`renv/library/`、`Manifest.toml` |
| **その他** | Terraform, Foundry, Hardhat, Godot, Unreal Engine, Hugo | `*.tfvars`、`.terraform.lock.hcl`、`out/`、`artifacts/`、`.godot/`、`Intermediate/` |

`cz stacks` で 62 すべてを一覧でき、`cz stacks laravel` で 1 つのスタックが除外するものをすべて表示します。使っているものがない？[リクエスト](https://www.contextzipcli.com/request-language?utm_source=github) するか、[自分で追加](https://github.com/akadeepesh/contextzip/blob/main/CONTRIBUTING.md#adding-a-new-language-or-framework) してください。テーブルのエントリ 1 つとテストケース 1 つです。

## その他の使い方

### ブラウザで

[contextzipcli.com](https://www.contextzipcli.com/?utm_source=github) は CLI と同じコードをページ内で実行します。

- **フォルダをドロップ**すると、ローカルでパックされます。ファイルがマシンの外に出ることはありません。
- **リポジトリのリンクを貼り付け**ると、公開リポジトリをパックします。ショートカット：リポジトリの URL の前に `contextzipcli.com/` を付けます（例：`contextzipcli.com/github.com/user/repo`）。
- **AI の返答をフォルダに適用**（Chrome と Edge）：フォルダと ZIP を選び、計画を確認すると、安全な変更が書き込まれます。

### クローンせずにリポジトリを

```bash
cz github.com/pallets/click
cz https://github.com/pallets/click/tree/main/src     # one branch, one folder
cz gh:you/private-repo --ref dev
cz gitlab.com/group/project                           # or gl:group/project
cz bitbucket.org/team/repo                            # or bb:team/repo
```

contextzip はホストの API 経由で 1 つのコミットをダウンロードし、他のプロジェクトと同じようにパックします。プライベートリポジトリには `GITHUB_TOKEN`（または `gh` のログイン）、`GITLAB_TOKEN`、`BITBUCKET_TOKEN` を使います。トークンはそれぞれのホストにしか送られません。GitHub のリポジトリでは、`cz apply reply.zip --pr` が AI の変更をコミットして**プルリクエストを作成**します。プッシュ権限がなければ先にフォークします。

### VS Code 拡張機能

[VS Code 用 contextzip](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip) は CLI を同梱しているので、Python なしで動きます。エクスプローラーの右クリックメニューから、プロジェクト全体、選択範囲、git の変更、GitHub リポジトリをパックできます。AI の ZIP がダウンロードフォルダに届くと、拡張機能が適用を提案します。各ファイルの状態は **AI Changes** ビューに表示され、安全な変更はワンステップで適用、コンフリクトは 3-way マージエディタで開きます。

### AI エージェント向け MCP サーバー

```bash
pip install "contextzip[mcp]"      # Python 3.10+
```

```json
{"mcpServers": {"contextzip": {"command": "contextzip", "args": ["mcp"]}}}
```

エージェントは、プロジェクトやリポジトリのパック、返答のプレビューと適用、スナップショットの一覧、プルリクエストの作成ができるようになります。全ツールは [CLI.md](https://github.com/akadeepesh/contextzip/blob/main/CLI.md#contextzip-mcp) を参照してください。

### タスクに必要なファイルを選ぶ

```bash
cz --prompt "add rate limiting to the login endpoint"
```

タスクを説明すると、contextzip がその単語をファイルの中から検索し、最も合うファイルを最大 10 個パックします。検索は手元のマシンで行われ、API キーは不要で、何も送信しません。ZIP にはタスクを説明する `prompt.txt` も入ります。`--dry-run` を付けると、どのファイルがなぜ選ばれるかを確認できます。

標準では単語で照合するので、コードで使っている単語を書いてください。"rate limit the login view" のほうが "stop people guessing passwords" よりうまくいきます。意味でもファイルを探せるようにする（"sign in" で `authenticate` も見つかる）には、スマート検索をオンにします：

```bash
cz config --smart-search      # 32 MB を一度だけダウンロード。その後はオフラインで動作
```

スマート検索も手元のマシンで動きます。pip の場合は numpy も必要です：`pip install "contextzip[search]"`。

Gemini API キーを設定している場合は、代わりに [Gemini](https://ai.google.dev/) がファイルを選びます。送られるのはファイルの**パスとサイズ**、プロンプト、検出したスタックだけで、ファイルの中身は決して送られません。常に手元で検索するには、`"ai"` の中に `"provider": "local"` を設定します。

### 手でファイルを選ぶ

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

ターミナル全画面のツリーです。スペースキー（またはマウス）でファイルやフォルダにチェックを入れ、`/` で絞り込み、トークン合計とモデルへの収まり具合がその場で変わるのを確認できます。Enter でチェックしたものだけをパック、`w` でプロジェクトの既定として保存します。フォルダにチェックを入れても、ルールや `.gitignore` が除外するもの（`node_modules/`、`.env`）は入りません。そうしたファイルを含めるには直接チェックします。その場合もシークレットファイルはマスクされます。引数なしの `cz include` と `cz exclude` でもこの画面が開きます。

ブラウザのタブで含める・除外するを設定することもできます：

```bash
cz config --ui
```

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/config-ui.png" width="820" alt="設定 UI：この ZIP のうち 4.4 MB はおそらくコードではないと示すパネルがあり、大きなファイル、PDF、データベースファイルなどの除外を提案している。その下に、フォルダごとのファイル数とサイズ付きのプロジェクトのチェックボックスツリー。">
</p>

ZIP に入れるものをチェックするローカルのブラウザタブです。各フォルダの大きさを表示し、おそらくコードではないものを指摘し、選択を `.contextzip/config.json` に保存します。サーバーは `127.0.0.1` にのみバインドされ、一度限りのセッショントークンが必要で、作業が終わると自動で終了します。

### 壊れたその瞬間にパック

```bash
cz watch -- npm run dev
```

contextzip がコマンドを実行して出力を監視します。スタックトレースが出たら（Python、Node.js、Java/Kotlin のエラーを認識）、`D` を押すと、エラー、すぐ使えるプロンプト、トレースに出てくるソースファイルを入れた ZIP ができます。

## コマンドリファレンス

| コマンド | 内容 |
|---|---|
| `cz` | スタックを検出し、ノイズを除外してプロジェクトをパック |
| `cz pick` | ターミナルのツリーでファイルを選択、トークン合計をリアルタイム表示 |
| `cz include PATH…` | これらのパス**だけ**をパック |
| `cz exclude PATTERN…` | これらのパターン**以外**をすべてパック |
| `cz --git-changes` | 変更済み・ステージ済み・未追跡のファイルだけをパック |
| `cz --prompt "task"` | タスクに必要なファイルだけをパックする |
| `cz tokens [PATH…]` | トークンの内訳と、Claude・ChatGPT・Gemini に収まるかを表示 |
| `cz github.com/user/repo` | GitHub・GitLab・Bitbucket のリポジトリをクローンせずにパック |
| `cz apply [ZIP]` | AI が返した ZIP を安全にプロジェクトへ書き戻す |
| `cz apply ZIP --pr` | GitHub リポジトリへの AI の返答をプルリクエストとして送る |
| `cz snapshots` | 送ったものの一覧（返答をマージする基準） |
| `cz init` | プロジェクトの初期設定：何がパックされるかを確認し既定値を保存 |
| `cz stacks` | contextzip が認識する言語とフレームワークを一覧 |
| `cz doctor` | このマシンですべてが動くかをチェック |
| `cz completions --install` | bash・zsh・fish・PowerShell のタブ補完 |
| `cz watch -- COMMAND` | コマンドを実行し、エラー発生時にデバッグ用コンテキストをパック |
| `cz config …` | スマート検索、ワークスペースの場所、任意の Gemini キー、ビジュアル設定 UI |
| `cz mcp` | AI エージェント向け MCP サーバーを起動 |
| `cz update` | 最新リリースに更新 |
| `cz setup-path` | pip が `cz` を PATH に入れなかったときに修正 |

<details>
<summary><b>実行フラグ</b>（<code>cz</code>、<code>include</code>、<code>exclude</code> で使用可）</summary>

<br>

| フラグ | 短縮形 | 説明 |
|---|---|---|
| `--include PATH` | `-i` | これらのパス以下のファイルだけを含める。除外されたパス（`.env` など）を指定すると戻せる。複数指定可。 |
| `--exclude PATTERN` | `-e` | 追加の除外パターン（gitignore 構文）。複数指定可。 |
| `--prompt TEXT` | `-p` | このタスクに必要なファイルだけをパックする。 |
| `--git-changes` | | git が変更ありと報告するファイルだけを含める。 |
| `--dry-run` | `-n` | ZIP を作らずに、何が含まれるかを表示する。 |
| `--output FILE` | `-o` | ZIP をこのパスに書き出す。 |
| `--no-clipboard` | | ZIP をクリップボードにコピーしない。 |
| `--no-gitignore` | | `.gitignore` を無視し、組み込みルールだけを使う。 |
| `--verbose` | `-v` | 含めた・除外したファイルをすべて一覧表示する。 |
| `--here` | | 今いるフォルダだけをパックする。 |
| `--from REPO` | | リモートリポジトリをパックする（またはリポジトリを先頭に書く：`cz github.com/user/repo`）。 |
| `--ref REF` | | `--from` のブランチ、タグ、コミット。 |
| `--max-tokens N` | | トークン予算（`150k`、`1.5m`）。超えた場合は何も書き出さない。 |
| `--trim` | | 予算と併用：収まるまで、生成ファイル、データ、テスト、ドキュメントの順に除外する。 |
| `--for MODEL` | | ZIP がこのモデルに収まるかを表示：`claude`、`chatgpt`、`gemini`。複数指定可。既定：すべて。 |
| `--plain` | | ステップごとに 1 行、バーや色なし。出力をパイプしたときもこの形式。 |
| `--json` | | ターミナル出力の代わりに JSON オブジェクトを 1 つ出力（エディタやスクリプト向け）。 |

</details>

すべてのコマンドが `-h` に対応しています。全サブコマンドの全フラグは **[CLI.md](https://github.com/akadeepesh/contextzip/blob/main/CLI.md)** または [オンラインリファレンス](https://www.contextzipcli.com/docs/cli?utm_source=github) を参照してください。

## 設定

設定ファイルはどちらも任意です。プロジェクトごとの設定は `.contextzip/config.json` にあり、手で編集するか `cz config --ui` で編集します。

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

`.contextzip/` は既定で git の対象外です。チームで設定を共有するには、ファイルを明示的にコミットします：`git add -f .contextzip/config.json`。Gemini API キーと個人の既定値はプロジェクトの外（`~/.config/contextzip/` または `%APPDATA%\contextzip\`）に保存されるので、コミットされることはありません。完全なガイドは [contextzipcli.com/docs/configuration](https://www.contextzipcli.com/docs/configuration?utm_source=github) にあります。

### どのルールが優先されるか

食い違ったときは、より具体的な指定が優先されます：

1. **入力したコマンド。** `exclude` / `--exclude` は常に除外します。`include` / `--include` は範囲を限定し、指定したファイルやフォルダは `.env` でも、`.gitignore` にあっても、設定で除外されていても含まれます。
2. **プロジェクト設定：** `always_include`、次に `always_exclude`。
3. **`.gitignore`。** `!pattern` で、組み込みルールが除外するファイル（`!.env.example` など）を戻せます。
4. 検出されたスタックの**組み込みルール**。

フォルダを含めるのは範囲の指定であり、上書きではありません。`cz include src/` でも `src/.env` や `src/` 内で `.gitignore` が無視するものは除外されます。含めるにはファイル自体を指定してください。どの経路で ZIP に入ったシークレットファイルでも、値はマスクされます。

<details>
<summary><b>常に除外されるもの</b></summary>

<br>

以下はスタックに関係なく**すべて**のプロジェクトに、`--git-changes` モードでも適用されます：

- **シークレットと認証情報：** `.env`、`.env.*`、`*.pem`、`*.key`、`*.p12`、`*.pfx`、`*.jks`、`*.keystore`、`*.ppk`、SSH 秘密鍵（`id_rsa`、`id_ed25519` など）、`.npmrc`、`.netrc`、`.pypirc`、`.pgpass`、Docker の認証設定、`.aws/credentials`、サービスアカウントと `*credentials*.json` ファイル、kubeconfig
- **インフラの state：** `*.tfstate`、`.terraform/`
- **バージョン管理とエディタ：** `.git/`、`.svn/`、`.hg/`、`.vscode/`、`.idea/`、スワップファイル、`.DS_Store`
- **ログ、キャッシュ、一時ファイル：** `*.log`、`logs/`、`.cache/`、`tmp/`、`*.tmp`、`*.bak`
- **バイナリとメディア：** 実行ファイル、共有ライブラリ、画像、動画、音声、フォント、アーカイブ
- **プロジェクトの定型ファイル：** `CHANGELOG`、`LICENSE`、`CONTRIBUTING`、`SECURITY.md`、`CODE_OF_CONDUCT.md`、GitHub の issue/PR テンプレート

戻すには、`cz include .env` で指定する、`always_include` に書く、`cz config --ui` でチェックする、`.gitignore` で除外を解除する（`!.env.example`）のいずれかです。

</details>

<details>
<summary><b>ファイルの置き場所</b></summary>

<br>

contextzip はすべてを git ルートの `.contextzip/` フォルダに置きます（`cz config --set-workspace` で変更可）：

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

古い出力は自動で片付けられます。`output/` はモードごとに最新の ZIP だけを残し、`snapshots/` は最新 10 件か 14 日以内のものを残します。inbox の返答が待っているスナップショットは決して消しません。

</details>

## Python API

contextzip はライブラリとしても使えます。関数は CLI と同じように動きますが、表示する代わりに普通の Python オブジェクトを返し、例外を投げます。

```python
from contextzip import get_files, get_git_changes, create_zip, apply_zip, fetch_remote

collection = get_files(include=["src/"], exclude=["*.log"])   # filtered like the CLI
pkg = create_zip(get_git_changes(), output="/tmp/changes.zip")
print(f"Packed {pkg.file_count} files → {pkg.zip_path}")

repo = fetch_remote("github.com/pallets/click")               # a repository, without cloning it
pkg = create_zip(get_files(repo.project_dir), output=repo.zip_path)
```

すべての例外は `ContextzipError` を継承します。完全なシグネチャは [API リファレンス](https://www.contextzipcli.com/docs/cli?utm_source=github#python-api) にあります。

## プライバシーとセキュリティ

- **既定でローカル。** パック、`apply`、`watch`、設定 UI はネットワークリクエストを一切行いません。
- **ネットワーク利用はオプトインです。** 使うのは次の場合だけです：Gemini キーがあるときの `--prompt`（ファイルのパス、サイズ、プロンプト、検出したスタックを送信。中身は送りません）、`cz config --smart-search`（Hugging Face からモデルを一度だけダウンロード）、リモートリポジトリのパック（ホストからダウンロード）、`apply --pr`（変更したファイルを GitHub にプッシュしてプルリクエストを作成）、`cz update` と `cz doctor --online`（PyPI に最新のバージョン番号を問い合わせ）。
- **テレメトリなし。** 何も収集・送信しません。
- **シークレットは除外またはマスクされます。** [シークレット](#シークレット) を参照。

脆弱性を見つけた場合は、[SECURITY.md](https://github.com/akadeepesh/contextzip/blob/main/SECURITY.md) に従って非公開で報告してください。

## 対応プラットフォーム

| | Windows | macOS | Linux |
|---|---|---|---|
| パック、`apply`、設定 | ✅ | ✅ | ✅ |
| ZIP をファイルとしてクリップボードへ | ✅ ネイティブ | ✅ Finder 経由 | ✅ X11（XWayland でも動作）、`wl-copy` または `xclip` |
| `cz watch` | ✅ | ✅ | ✅ |
| スタンドアロンビルド（Python 不要） | ✅ x64 | ✅ Apple Silicon と Intel | ✅ x64 と arm64、glibc 2.35+ |

クリップボードが使えない場合、contextzip は ZIP を選択した状態で出力フォルダを開き、理由を表示します。

## コントリビュート

コントリビュートを歓迎します。特に**新しい言語とフレームワーク**：`contextzip/stacks.py` にエントリ 1 つ、`PATTERNS` リスト、テストケース 1 つです。手順は [CONTRIBUTING.md](https://github.com/akadeepesh/contextzip/blob/main/CONTRIBUTING.md) にあります。コードを書くのはちょっと、という方は [機能をリクエスト](https://www.contextzipcli.com/request-feature?utm_source=github) または [言語をリクエスト](https://www.contextzipcli.com/request-language?utm_source=github) してください。どちらも 👍 の数で並ぶ GitHub issue になります。

```bash
git clone https://github.com/akadeepesh/contextzip
cd contextzip
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e . pytest
python -m pytest
```

contextzip で時間が節約できたら、⭐ を付けてもらえると他の人が見つけやすくなります。

## ライセンス

[MIT](https://github.com/akadeepesh/contextzip/blob/main/LICENSE) © Deepesh

<p align="center"><sub>
  制作：<a href="https://akadeepesh.com?ref=github">Deepesh Kumar</a>。チーム向けにこうした自動化ツールを作っています：<a href="https://akadeepesh.com?ref=github">お問い合わせ</a>。
</sub></p>
