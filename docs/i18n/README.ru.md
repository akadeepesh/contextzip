<div align="center">

<img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/logo.svg" width="72" height="72" alt="">

# contextzip

### Весь ваш код в бесплатном AI-чате. Изменения — обратно в проект.

Без платной подписки, без агента для кода, без API-ключа.<br>
Одна команда упаковывает нужные файлы для бесплатных ChatGPT, Claude или Gemini.<br>
Другая записывает ответ AI в ваш проект и не теряет ваши собственные правки.

[![PyPI](https://img.shields.io/pypi/v/contextzip?color=3fb950&label=pypi)](https://pypi.org/project/contextzip/)
[![npm](https://img.shields.io/npm/v/@contextzip/cli?color=3fb950&label=npm)](https://www.npmjs.com/package/@contextzip/cli)
[![VS Code](https://img.shields.io/badge/vs%20code-extension-3fb950)](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip)
[![Tests](https://img.shields.io/github/actions/workflow/status/akadeepesh/contextzip/tests.yml?branch=main&label=tests)](https://github.com/akadeepesh/contextzip/actions/workflows/tests.yml)
[![Downloads](https://static.pepy.tech/personalized-badge/contextzip?period=total&units=INTERNATIONAL_SYSTEM&left_color=GREY&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/contextzip)
[![License: MIT](https://img.shields.io/badge/license-MIT-3fb950.svg)](https://github.com/akadeepesh/contextzip/blob/main/LICENSE)
[![akadeepesh/contextzip MCP server](https://glama.ai/mcp/servers/akadeepesh/contextzip/badges/score.svg)](https://glama.ai/mcp/servers/akadeepesh/contextzip)

**[Попробовать в браузере](https://www.contextzipcli.com/?utm_source=github)** &nbsp;·&nbsp;
[Документация](https://www.contextzipcli.com/docs/getting-started?utm_source=github) &nbsp;·&nbsp;
[Справка по CLI](https://github.com/akadeepesh/contextzip/blob/main/CLI.md) &nbsp;·&nbsp;
[История изменений](https://github.com/akadeepesh/contextzip/blob/main/CHANGELOG.md)

🌐 [English](https://github.com/akadeepesh/contextzip/blob/main/README.md) · [简体中文](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.zh-CN.md) · [日本語](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ja.md) · [한국어](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ko.md) · [Español](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.es.md) · [Português](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.pt-BR.md) · **Русский**

</div>

> [!NOTE]
> Это перевод английского README, он может немного отставать. При расхождениях верна [английская версия](https://github.com/akadeepesh/contextzip/blob/main/README.md). Команды и вывод терминала оставлены на английском.

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/readme-demo.svg" width="100%" alt="Три шага. Упаковка: cz сканирует 37 949 файлов и упаковывает 62 нужных. Вставка: прикрепите ZIP в AI-чате и получите ZIP с изменениями. Применение: cz apply вливает их в проект и сохраняет ваши собственные правки.">
</p>

```bash
pip install contextzip      # or: npm i -g @contextzip/cli  ·  brew install akadeepesh/tap/contextzip
cz                          # zip the right files and put the ZIP on your clipboard
cz apply                # write the AI's reply back into your project
```

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/contextzip-demo.gif" width="100%" alt="Демо в терминале: cz упаковывает 10 файлов приложения на Vite и FastAPI и отбрасывает 2 411 (node_modules, .git, .env). После ответа AI cz apply записывает 3 файла и сливает backend/main.py с правкой самого пользователя.">
</p>

<p align="center">
  Не хотите ничего устанавливать? <a href="https://www.contextzipcli.com/?utm_source=github">Перетащите папку на contextzipcli.com</a>. Она упаковывается прямо в браузере и никуда не загружается.<br>
  <a href="https://youtu.be/9FnYfyB3qd8">▶ Весь цикл за 72 секунды</a>
</p>

---

## Зачем

Каждая сессия программирования с AI в веб-чате начинается одинаково: найти нужные файлы, вручную выкинуть `node_modules`, заархивировать, загрузить. Потом самое медленное: копировать правки AI обратно файл за файлом в нужные папки и надеяться, что не затёр то, что сам успел поменять.

contextzip берёт на себя оба направления.

| | |
|---|---|
| **Знает ваш стек** | 62 языка и фреймворка, от Next.js, Django и Spring Boot до .NET, Laravel, Flutter и C++. У каждого свои правила, что исключать, а монорепозиторий получает все подходящие. |
| **Отсекает лишнее** | Зависимости, результаты сборки, кэши, lock-файлы, бинарники и всё, что есть в вашем `.gitignore`. В репозитории сайта этого проекта это 37 887 из 37 949 файлов. |
| **Никогда не отправляет секреты** | `.env`, приватные ключи, облачные учётные данные и состояние Terraform не попадают в архив. Если включить `.env` намеренно, ключи останутся, а каждое значение превратится в `[REDACTED]`. |
| **Вставляется как файл** | ZIP попадает в буфер обмена как настоящий файл, со структурой папок. Ctrl+V в Claude, ChatGPT или Gemini — и он прикреплён. |
| **Возвращает изменения** | `cz apply` находит, куда относится каждый вернувшийся файл, и делает трёхстороннее слияние со снимком того, что вы отправили. Конфликты и обрезанные файлы ждут вашего решения. |
| **Остаётся на вашей машине** | Без телеметрии. Упаковка и применение не делают сетевых запросов. |

## Сравнение

Другие инструменты превращают репозиторий в один текстовый файл, который читает AI. contextzip отправляет настоящие файлы, а его главная задача — обратный путь.

| | contextzip | [repomix](https://github.com/yamadashy/repomix) | [gitingest](https://github.com/coderamp-labs/gitingest) | [code2prompt](https://github.com/mufeedvh/code2prompt) |
|---|---|---|---|---|
| Результат | ZIP с настоящими файлами | Один текстовый файл (XML, Markdown, JSON) | Одна текстовая выжимка | Один промпт по шаблону |
| Применяет изменения AI обратно | **Да**, трёхстороннее слияние | Нет | Нет | Нет |
| Ответ в репозиторий как pull request | **Да** | Нет | Нет | Нет |
| Что исключает | Правила для 62 стеков плюс `.gitignore` | Один список по умолчанию плюс `.gitignore` | `.gitignore` и ваши шаблоны | `.gitignore` и ваши glob-шаблоны |
| Секреты | Исключаются, а при включении маскируются | Подозрительные файлы пропускаются | В документации не описано | В документации не описано |
| Удалённые репозитории без клонирования | GitHub, GitLab, Bitbucket | GitHub | GitHub | В документации не описано |
| Где работает | Терминал, браузер, VS Code, MCP | Терминал, браузер, MCP | Терминал, браузер | Терминал, MCP |

Если нужно, чтобы AI только *прочитал* репозиторий, подойдёт любой из них, а один текстовый файл можно вставить в большее число мест, чем ZIP. repomix ещё умеет сжимать код до сигнатур, чего contextzip пока не делает. Если же нужно вернуть правки AI в свой код — для этого и есть contextzip.

<sub>Данные в остальных столбцах взяты из документации каждого проекта по состоянию на октябрь 2026 года. <a href="https://github.com/akadeepesh/contextzip/issues/new/choose">Исправления приветствуются.</a></sub>

## Установка

```bash
pip install contextzip                    # Python 3.9+   (also: pipx install, uv tool install)
npm install -g @contextzip/cli            # no Python needed, any OS
brew install akadeepesh/tap/contextzip    # macOS, Linux
```

Любой способ устанавливает две одинаковые команды: `contextzip` и более короткую `cz`. Чтобы обновиться позже, выполните `contextzip update`.

**Автодополнение по Tab:** `cz completions --install` настраивает его для вашей оболочки (bash, zsh, fish или PowerShell), для обоих имён. Откройте новый терминал, и `cz ap<Tab>` дополнится до `cz apply`. Если что-то не работает, `cz doctor` проверит установку.

<details>
<summary><b>Другие способы установки</b>: Scoop, прямая загрузка, VS Code, MCP или попробовать без установки</summary>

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

- **Прямая загрузка:** скачайте архив из [последнего релиза](https://github.com/akadeepesh/contextzip/releases/latest), распакуйте и добавьте папку `contextzip` в PATH. Есть сборки для Windows x64, macOS (Apple Silicon и Intel) и Linux x64/arm64 (glibc 2.35 или новее).
- **VS Code:** установите [contextzip из Marketplace](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip) или выполните `code --install-extension contextzip.contextzip`. CLI уже включён.
- **AI-агенты:** `pip install "contextzip[mcp]"` и зарегистрируйте `contextzip mcp` как MCP-сервер (Python 3.10+).
- **Без установки:** [contextzipcli.com](https://www.contextzipcli.com/?utm_source=github).

</details>

<details>
<summary><b>"<code>cz</code> is not recognized" / "command not found"</b></summary>

<br>

pip установил contextzip, но положил команду `cz` в папку, где терминал её не ищет. Так часто бывает с Python из Microsoft Store в Windows и с `pip install --user` в macOS и Linux. Сам Python работает всегда, так что пусть contextzip сам исправит PATH:

```bash
python -m contextzip setup-path     # macOS / Linux: python3 -m contextzip setup-path
```

В Windows это добавит папку в пользовательский PATH (права администратора не нужны). В macOS и Linux — одну строку в файл запуска оболочки. Откройте новый терминал, и `cz` заработает. До тех пор `python -m contextzip` умеет всё то же, что `cz`. Если ставили через pipx, выполните `pipx ensurepath`; через uv — `uv tool update-shell`.

</details>

## Быстрый старт

```bash
cd ~/projects/my-app
cz
```

Флаги не нужны. contextzip определяет фреймворк, отсекает лишнее, записывает `codebase.zip` и копирует его в буфер обмена:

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

В конвейере, в CI или с `--plain` тот же запуск печатает по одной простой строке на шаг. Вставьте ZIP в AI-инструмент, попросите что нужно, а когда он вернёт файлы:

```bash
cz apply
```

Самые частые команды:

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

## Применение изменений AI

```bash
cz apply              # picks up a ZIP from .contextzip/inbox/
cz apply fix.zip      # or point at one directly
cz apply --dry-run    # preview without writing anything
```

AI-инструменты возвращают ZIP в самом разном виде: обёрнутым в лишнюю папку, относительно подпапки, без структуры папок, с разделителями Windows. `apply` всё равно находит для каждого файла его настоящее место в проекте.

Каждый ZIP, созданный contextzip, сохраняется как локальный **снимок** (никуда не загружается). Когда приходит ответ, сравниваются три версии каждого файла: что вы отправили, что сейчас на диске и что вернулось.

| Статус | Значение | По умолчанию |
|---|---|---|
| **New** / **Modified** | Новый файл, или его изменил только AI | Записывается |
| **Merged** | Изменили оба, в разных местах | Записывается (трёхстороннее слияние) |
| **Unchanged** | Уже совпадает, включая уже применённые изменения | Пропускается |
| **Conflict** | Оба изменили одни и те же или соседние строки | Решаете вы |
| **Partial** | AI вернул урезанный файл (`// ... rest unchanged`) | Решаете вы |
| **Moved** | AI переместил или переименовал файл | Записывается по новому пути; старый файл остаётся, если вы не решите иначе |
| **Drifted** / **Deleted** / **Untracked** / **Ambiguous** / **Delete requested** | Без вас безопасно применить нельзя | Решаете вы |

Когда нужно решение, вы выбираете: применить безопасные изменения сейчас, сравнить бок о бок в браузере (`--review`), разрешить в редакторе слияния VS Code (`--editor`) или применить всё. Окончания строк никогда не считаются изменением, замаскированные секреты никогда не перезаписываются заглушками, а файлы удаляются только с вашего явного согласия.

В каждом ZIP есть и короткий `CONTEXTZIP.md`, который объясняет AI, как ответить, чтобы ответ применился чисто: полные файлы, те же пути, перечень перемещений и удалений.

## Секреты

Файлы с секретами исключаются из любого проекта, каким бы ни был стек: `.env` и `.env.*`, `*.pem`, `*.key`, хранилища ключей, приватные SSH-ключи, `.npmrc`, `.netrc`, файлы облачных учётных данных, kubeconfig и состояние Terraform.

Если AI нужно увидеть, какие настройки существуют, включите файл намеренно. Ключи и комментарии сохраняются, значения — нет:

```bash
# .env on disk                          # .env in the ZIP
DATABASE_URL=postgres://u:pw@db/app     DATABASE_URL=[REDACTED]
export API_KEY="sk-live-…"  # prod      export API_KEY="[REDACTED]"  # prod
```

`application.properties` и `application.yml` из Spring Boot всегда маскируются так же: это конфигурация, которая нужна AI, и в ней часто лежат настоящие пароли:

```bash
# application.properties on disk                       # in the ZIP
spring.datasource.url=jdbc:postgresql://app:pw@db/app   spring.datasource.url=jdbc:postgresql://app:[REDACTED]@db/app
spring.datasource.password=hunter2                      spring.datasource.password=[REDACTED]
jwt.secret=${JWT_SECRET:dev-secret}                     jwt.secret=${JWT_SECRET:[REDACTED]}
```

Когда файл возвращается, `apply` сохраняет ваши настоящие значения. Установите `limits.redact_secrets: true`, чтобы маскировать ещё и API-ключи, токены и блоки приватных ключей, зашитые в обычные файлы. Перед тем как делиться чувствительным проектом, `cz --dry-run --verbose` покажет, что именно попадёт в архив.

## Стеки

contextzip определяет стек по файлам-маркерам (`package.json`, `pyproject.toml`, `pom.xml`, `*.csproj`, `composer.json`, `pubspec.yaml`, `Cargo.toml`, `go.mod`) и зависимостям, перечисленным в них. Он заглядывает на пару уровней вглубь и читает файлы workspace, поэтому монорепозиторий с фронтендом на React и бэкендом на Spring Boot получает оба набора правил. Папка со скриптами без файла проекта распознаётся по типам файлов.

| Экосистема | Распознаваемые фреймворки | Что исключается, например |
|---|---|---|
| **JavaScript / TypeScript** | Next.js, Nuxt, SvelteKit, Astro, Remix, Gatsby, Angular, Vue, Svelte, Vite, NestJS, Expo, React Native, Electron, Tauri, Bun, Deno | `node_modules/`, `.next/`, `.nuxt/`, `.svelte-kit/`, `dist/`, `coverage/`, lock-файлы, `*.min.js` |
| **Python** | Django, FastAPI, Flask, Jupyter | `__pycache__/`, `.venv/`, `*.pyc`, `.pytest_cache/`, `*.egg-info/`, веса моделей |
| **Java / Kotlin / Scala / Clojure** | Spring Boot, Android | `target/`, `build/`, `.gradle/`, `*.class`, `*.jar`, обёртки сборки, файлы IDE |
| **C# / .NET** | Unity | `bin/`, `obj/`, `.vs/`, `*.nupkg`; для Unity: `Library/`, `*.meta`, сцены и префабы |
| **PHP** | Laravel, Symfony, WordPress | `vendor/`, `composer.lock`, `storage/framework/`, `var/`, ядро WordPress и `wp-config.php` |
| **Swift / Dart** | Xcode, SwiftPM, CocoaPods, Flutter | `.build/`, `DerivedData/`, `Pods/`, `*.pbxproj`, `.dart_tool/`, `*.g.dart` |
| **C / C++** | CMake, Meson, Autotools, MSBuild, Bazel | `build/`, `cmake-build-*/`, `CMakeCache.txt`, `*.o`, `*.obj`, `bazel-*/` |
| **Rust, Go, Zig, Nim** | | `target/`, `Cargo.lock`, `vendor/`, `go.sum`, `zig-out/` |
| **Ruby** | Rails, Jekyll | `vendor/bundle/`, `tmp/`, `log/`, `storage/`, `_site/` |
| **Elixir / Erlang** | Phoenix | `_build/`, `deps/`, `mix.lock`, `*.beam` |
| **Haskell, OCaml, R, Julia, Lua, Perl** | | `dist-newstyle/`, `_build/`, `renv/library/`, `Manifest.toml` |
| **Другое** | Terraform, Foundry, Hardhat, Godot, Unreal Engine, Hugo | `*.tfvars`, `.terraform.lock.hcl`, `out/`, `artifacts/`, `.godot/`, `Intermediate/` |

`cz stacks` выводит все 62, а `cz stacks laravel` показывает всё, что исключает один из них. Нет вашего? [Попросите](https://www.contextzipcli.com/request-language?utm_source=github) или [добавьте сами](https://github.com/akadeepesh/contextzip/blob/main/CONTRIBUTING.md#adding-a-new-language-or-framework): одна запись в таблице и один тест.

## Другие способы использования

### В браузере

[contextzipcli.com](https://www.contextzipcli.com/?utm_source=github) выполняет тот же код, что и CLI, прямо на странице.

- **Перетащите папку** — она упакуется локально. Файлы не покидают вашу машину.
- **Вставьте ссылку на репозиторий**, чтобы упаковать публичный репозиторий. Сокращение: допишите `contextzipcli.com/` перед URL репозитория, например `contextzipcli.com/github.com/user/repo`.
- **Примените ответ AI** к своей папке (Chrome и Edge): выберите папку и ZIP, просмотрите план, и безопасные изменения запишутся сами.

### Репозиторий без клонирования

```bash
cz github.com/pallets/click
cz https://github.com/pallets/click/tree/main/src     # one branch, one folder
cz gh:you/private-repo --ref dev
cz gitlab.com/group/project                           # or gl:group/project
cz bitbucket.org/team/repo                            # or bb:team/repo
```

contextzip скачивает один коммит через API хостинга и упаковывает его как любой другой проект. Для приватных репозиториев используются `GITHUB_TOKEN` (или ваш вход в `gh`), `GITLAB_TOKEN` или `BITBUCKET_TOKEN`; токен отправляется только своему хостингу. Для репозитория на GitHub `cz apply reply.zip --pr` коммитит изменения AI и **открывает pull request**, а если у вас нет прав на push, сначала делает форк.

### Расширение для VS Code

[contextzip для VS Code](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip) включает CLI, поэтому работает без Python. Упаковывайте проект, выделение, изменения git или репозиторий GitHub из контекстного меню проводника. Когда ZIP от AI попадает в «Загрузки», расширение предлагает его применить: статус каждого файла виден в панели **AI Changes**, безопасные изменения применяются в один шаг, а конфликты открываются в трёхстороннем редакторе слияния.

### MCP-сервер для AI-агентов

```bash
pip install "contextzip[mcp]"      # Python 3.10+
```

```json
{"mcpServers": {"contextzip": {"command": "contextzip", "args": ["mcp"]}}}
```

После этого агент может упаковать проект или репозиторий, просмотреть и применить ответ, вывести список снимков и открыть pull request. Все инструменты описаны в [CLI.md](https://github.com/akadeepesh/contextzip/blob/main/CLI.md#contextzip-mcp).

### Выбор файлов под задачу

```bash
cz --prompt "add rate limiting to the login endpoint"
```

Опишите задачу, и contextzip найдёт её слова в ваших файлах и упакует наиболее подходящие, до 10 штук. Поиск идёт на вашем компьютере, API-ключ не нужен, ничего не отправляется. В ZIP также попадёт `prompt.txt` с описанием задачи, а `--dry-run` покажет, какие файлы будут выбраны и почему.

По умолчанию сравниваются слова, поэтому используйте слова из вашего кода: "rate limit the login view" сработает лучше, чем "stop people guessing passwords". Чтобы файлы находились и по смыслу, например `authenticate` по запросу "sign in", включите умный поиск:

```bash
cz config --smart-search      # одна загрузка 32 МБ, затем работает без сети
```

Умный поиск тоже работает на вашем компьютере. При установке через pip ему также нужен numpy: `pip install "contextzip[search]"`.

Если у вас настроен API-ключ Gemini, файлы выбирает [Gemini](https://ai.google.dev/). Он получает **пути и размеры** файлов, ваш промпт и определённый стек, но никогда не содержимое. Чтобы всегда искать на своём компьютере, задайте `"provider": "local"` внутри `"ai"`.

### Выбрать файлы вручную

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

Полноэкранное дерево в терминале: отмечайте файлы и папки пробелом (или мышью), фильтруйте через `/` и смотрите, как меняются число токенов и заполнение контекста модели. Enter упаковывает ровно то, что отмечено; `w` сохраняет выбор как вариант по умолчанию для проекта. Отметка папки никогда не тянет за собой то, что исключают правила или `.gitignore` (`node_modules/`, `.env`); чтобы включить такой файл, отметьте его напрямую — секреты всё равно будут замаскированы. `cz include` и `cz exclude` без аргументов тоже открывают это дерево.

Или настройте включения и исключения во вкладке браузера:

```bash
cz config --ui
```

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/config-ui.png" width="820" alt="Интерфейс настройки: панель сообщает, что 4,4 МБ этого ZIP, вероятно, не код, и предлагает исключить большие файлы, PDF, файлы баз данных и прочее; ниже — дерево проекта с флажками, числом файлов и размером каждой папки.">
</p>

Локальная вкладка браузера, где вы отмечаете, что войдёт в ZIP. Она показывает размер каждой папки, подсказывает, что скорее всего не код, и сохраняет выбор в `.contextzip/config.json`. Сервер слушает только `127.0.0.1`, требует одноразовый токен сессии и сам завершается, когда вы закончили.

### Упаковать в момент, когда что-то сломалось

```bash
cz watch -- npm run dev
```

contextzip запускает вашу команду и следит за её выводом. Когда появляется трассировка стека (распознаются ошибки Python, Node.js и Java/Kotlin), нажмите `D` и получите ZIP с ошибкой, готовым промптом и исходными файлами, упомянутыми в трассировке.

## Справка по командам

| Команда | Что делает |
|---|---|
| `cz` | Определяет стек, отсекает лишнее и упаковывает проект |
| `cz pick` | Выбор файлов в дереве в терминале, с подсчётом токенов на лету |
| `cz include PATH…` | Упаковать **только** эти пути |
| `cz exclude PATTERN…` | Упаковать всё, **кроме** этих шаблонов |
| `cz --git-changes` | Упаковать только изменённые, проиндексированные и неотслеживаемые файлы |
| `cz --prompt "task"` | Упаковать только файлы, нужные для задачи |
| `cz tokens [PATH…]` | Показать, где токены, и влезает ли в Claude, ChatGPT и Gemini |
| `cz github.com/user/repo` | Упаковать репозиторий GitHub, GitLab или Bitbucket без клонирования |
| `cz apply [ZIP]` | Безопасно записать ZIP, возвращённый AI, в проект |
| `cz apply ZIP --pr` | Отправить ответ AI для репозитория GitHub как pull request |
| `cz snapshots` | Список отправленного, с которым сливаются ответы |
| `cz init` | Настроить проект: посмотреть, что будет упаковано, и сохранить настройки |
| `cz stacks` | Список языков и фреймворков, которые знает contextzip |
| `cz doctor` | Проверить, что на этой машине всё работает |
| `cz completions --install` | Автодополнение по Tab для bash, zsh, fish или PowerShell |
| `cz watch -- COMMAND` | Запустить команду и упаковать отладочный контекст при ошибке |
| `cz config …` | Умный поиск, расположение рабочей папки, необязательный ключ Gemini и визуальный интерфейс настроек |
| `cz mcp` | Запустить MCP-сервер для AI-агентов |
| `cz update` | Обновиться до последнего релиза |
| `cz setup-path` | Добавить `cz` в PATH, если pip этого не сделал |

<details>
<summary><b>Флаги запуска</b> (работают с <code>cz</code>, <code>include</code> и <code>exclude</code>)</summary>

<br>

| Флаг | Кратко | Описание |
|---|---|---|
| `--include PATH` | `-i` | Включать только файлы по этим путям. Явно названный исключённый путь (например, `.env`) возвращается. Можно повторять. |
| `--exclude PATTERN` | `-e` | Дополнительные шаблоны исключения (синтаксис gitignore). Можно повторять. |
| `--prompt TEXT` | `-p` | Упаковать только файлы, нужные для этой задачи. |
| `--git-changes` | | Включать только файлы, которые git считает изменёнными. |
| `--dry-run` | `-n` | Показать, что будет включено, не создавая ZIP. |
| `--output FILE` | `-o` | Записать ZIP ровно по этому пути. |
| `--no-clipboard` | | Не копировать ZIP в буфер обмена. |
| `--no-gitignore` | | Игнорировать `.gitignore` и использовать только встроенные правила. |
| `--verbose` | `-v` | Перечислить все включённые и исключённые файлы. |
| `--here` | | Упаковать только текущую папку. |
| `--from REPO` | | Упаковать удалённый репозиторий (или просто укажите репозиторий первым: `cz github.com/user/repo`). |
| `--ref REF` | | Ветка, тег или коммит для `--from`. |
| `--max-tokens N` | | Бюджет токенов (`150k`, `1.5m`). При превышении ничего не записывается. |
| `--trim` | | Вместе с бюджетом: исключать сгенерированные файлы, данные, тесты и документацию, в этом порядке, пока не влезет. |
| `--for MODEL` | | Показать, влезает ли ZIP в эту модель: `claude`, `chatgpt` или `gemini`. Можно повторять. По умолчанию: все. |
| `--plain` | | По строке на шаг, без индикаторов и цвета. Так же выглядит вывод, направленный в конвейер. |
| `--json` | | Вывести один JSON-объект вместо обычного вывода — для редакторов и скриптов. |

</details>

Все команды поддерживают `-h`. Все флаги всех подкоманд — в **[CLI.md](https://github.com/akadeepesh/contextzip/blob/main/CLI.md)** или в [онлайн-справке](https://www.contextzipcli.com/docs/cli?utm_source=github).

## Настройка

Оба файла настроек необязательны. Настройки проекта хранятся в `.contextzip/config.json`; редактируйте его вручную или через `cz config --ui`.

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

`.contextzip/` по умолчанию игнорируется git. Чтобы поделиться настройками с командой, закоммитьте файл явно: `git add -f .contextzip/config.json`. Ваш API-ключ Gemini и личные настройки лежат вне проекта (`~/.config/contextzip/` или `%APPDATA%\contextzip\`), поэтому никогда не попадут в коммит. Полное руководство — на [contextzipcli.com/docs/configuration](https://www.contextzipcli.com/docs/configuration?utm_source=github).

### Какое правило главнее

При расхождении побеждает более конкретный источник:

1. **Набранная вами команда.** `exclude` / `--exclude` всегда исключает файл. `include` / `--include` ограничивает запуск, а названный вами файл или папка включается, даже если это `.env`, он есть в `.gitignore` или исключён в настройках.
2. **Настройки проекта:** сначала `always_include`, затем `always_exclude`.
3. **Ваш `.gitignore`.** Шаблон `!pattern` в нём возвращает файл, который встроенные правила отбросили бы, например `!.env.example`.
4. **Встроенные правила** для определённого стека.

Включение папки — это ограничение области, а не переопределение: `cz include src/` всё равно исключит `src/.env` и всё, что `.gitignore` игнорирует внутри `src/`. Чтобы включить такой файл, назовите его явно. У файла с секретами, попавшего в ZIP любым из этих путей, значения маскируются.

<details>
<summary><b>Что исключается всегда</b></summary>

<br>

Это действует для **любого** проекта, независимо от стека, и в режиме `--git-changes` тоже:

- **Секреты и учётные данные:** `.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `*.keystore`, `*.ppk`, приватные SSH-ключи (`id_rsa`, `id_ed25519`, …), `.npmrc`, `.netrc`, `.pypirc`, `.pgpass`, настройки аутентификации Docker, `.aws/credentials`, сервисные аккаунты и файлы `*credentials*.json`, kubeconfig
- **Состояние инфраструктуры:** `*.tfstate`, `.terraform/`
- **Системы контроля версий и редакторы:** `.git/`, `.svn/`, `.hg/`, `.vscode/`, `.idea/`, swap-файлы, `.DS_Store`
- **Логи, кэши и временные файлы:** `*.log`, `logs/`, `.cache/`, `tmp/`, `*.tmp`, `*.bak`
- **Бинарники и медиа:** исполняемые файлы, разделяемые библиотеки, изображения, видео, аудио, шрифты и архивы
- **Служебные файлы проекта:** `CHANGELOG`, `LICENSE`, `CONTRIBUTING`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, шаблоны issue/PR для GitHub

Чтобы вернуть один из них, назовите его в `cz include .env`, добавьте в `always_include`, отметьте в `cz config --ui` или снимите игнорирование в `.gitignore` (`!.env.example`).

</details>

<details>
<summary><b>Куда сохраняются файлы</b></summary>

<br>

contextzip хранит всё в папке `.contextzip/` в корне git-репозитория (меняется через `cz config --set-workspace`):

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

Старые результаты удаляются автоматически: в `output/` остаётся последний ZIP для каждого режима, а в `snapshots/` — 10 последних снимков или моложе 14 дней, и никогда не удаляется тот, которого ждёт ответ во входящих.

</details>

## Python API

contextzip — это ещё и библиотека. Функции ведут себя как CLI, но возвращают обычные объекты Python и выбрасывают исключения вместо вывода на экран.

```python
from contextzip import get_files, get_git_changes, create_zip, apply_zip, fetch_remote

collection = get_files(include=["src/"], exclude=["*.log"])   # filtered like the CLI
pkg = create_zip(get_git_changes(), output="/tmp/changes.zip")
print(f"Packed {pkg.file_count} files → {pkg.zip_path}")

repo = fetch_remote("github.com/pallets/click")               # a repository, without cloning it
pkg = create_zip(get_files(repo.project_dir), output=repo.zip_path)
```

Все исключения наследуются от `ContextzipError`. Полные сигнатуры — в [справке по API](https://www.contextzipcli.com/docs/cli?utm_source=github#python-api).

## Конфиденциальность и безопасность

- **Локально по умолчанию.** Упаковка, `apply`, `watch` и интерфейс настроек никогда не делают сетевых запросов.
- **Сеть используется только по вашему выбору.** Её используют лишь: `--prompt`, если у вас есть ключ Gemini (отправляет пути и размеры файлов, ваш промпт и определённый стек, но не содержимое), `cz config --smart-search` (один раз скачивает модель с Hugging Face), упаковка удалённого репозитория (скачивает его с хостинга), `apply --pr` (отправляет изменённые файлы на GitHub и открывает pull request), а также `cz update` и `cz doctor --online` (запрашивают у PyPI номер последней версии).
- **Без телеметрии.** Ничего не собирается и никуда не отправляется.
- **Секреты исключаются или маскируются.** См. [Секреты](#секреты).

Нашли уязвимость? Следуйте [SECURITY.md](https://github.com/akadeepesh/contextzip/blob/main/SECURITY.md) и сообщите о ней приватно.

## Поддерживаемые платформы

| | Windows | macOS | Linux |
|---|---|---|---|
| Упаковка, `apply`, настройки | ✅ | ✅ | ✅ |
| ZIP в буфере обмена как файл | ✅ нативно | ✅ через Finder | ✅ X11 (работает под XWayland), `wl-copy` или `xclip` |
| `cz watch` | ✅ | ✅ | ✅ |
| Автономная сборка (без Python) | ✅ x64 | ✅ Apple Silicon и Intel | ✅ x64 и arm64, glibc 2.35+ |

Если буфер обмена недоступен, contextzip открывает папку с результатом, выделив ZIP, и объясняет причину.

## Участие в разработке

Вклад приветствуется, особенно **новые языки и фреймворки**: одна запись в `contextzip/stacks.py`, список `PATTERNS` и один тест. [CONTRIBUTING.md](https://github.com/akadeepesh/contextzip/blob/main/CONTRIBUTING.md) проведёт по шагам. Не хотите писать код? [Предложите функцию](https://www.contextzipcli.com/request-feature?utm_source=github) или [попросите свой язык](https://www.contextzipcli.com/request-language?utm_source=github); и то и другое становится issue на GitHub, отсортированным по 👍.

```bash
git clone https://github.com/akadeepesh/contextzip
cd contextzip
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e . pytest
python -m pytest
```

Если contextzip экономит вам время, ⭐ поможет другим его найти.

## Лицензия

[MIT](https://github.com/akadeepesh/contextzip/blob/main/LICENSE) © Deepesh

<p align="center"><sub>
  Автор — <a href="https://akadeepesh.com?ref=github">Deepesh Kumar</a>. Я делаю такие инструменты автоматизации для команд: <a href="https://akadeepesh.com?ref=github">напишите мне</a>.
</sub></p>
