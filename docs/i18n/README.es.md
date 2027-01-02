<div align="center">

<img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/logo.svg" width="72" height="72" alt="">

# contextzip

### Todo tu código en un chat de IA gratuito. Los cambios, de vuelta en tu proyecto.

Sin plan de pago, sin agente de programación, sin clave de API.<br>
Un comando comprime los archivos correctos para ChatGPT, Claude o Gemini gratis.<br>
Otro escribe la respuesta de la IA en tu proyecto, sin perder tus propios cambios.

[![PyPI](https://img.shields.io/pypi/v/contextzip?color=3fb950&label=pypi)](https://pypi.org/project/contextzip/)
[![npm](https://img.shields.io/npm/v/@contextzip/cli?color=3fb950&label=npm)](https://www.npmjs.com/package/@contextzip/cli)
[![VS Code](https://img.shields.io/badge/vs%20code-extension-3fb950)](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip)
[![Tests](https://img.shields.io/github/actions/workflow/status/akadeepesh/contextzip/tests.yml?branch=main&label=tests)](https://github.com/akadeepesh/contextzip/actions/workflows/tests.yml)
[![Downloads](https://static.pepy.tech/personalized-badge/contextzip?period=total&units=INTERNATIONAL_SYSTEM&left_color=GREY&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/contextzip)
[![License: MIT](https://img.shields.io/badge/license-MIT-3fb950.svg)](https://github.com/akadeepesh/contextzip/blob/main/LICENSE)
[![akadeepesh/contextzip MCP server](https://glama.ai/mcp/servers/akadeepesh/contextzip/badges/score.svg)](https://glama.ai/mcp/servers/akadeepesh/contextzip)

**[Pruébalo en el navegador](https://www.contextzipcli.com/?utm_source=github)** &nbsp;·&nbsp;
[Documentación](https://www.contextzipcli.com/docs/getting-started?utm_source=github) &nbsp;·&nbsp;
[Referencia de la CLI](https://github.com/akadeepesh/contextzip/blob/main/CLI.md) &nbsp;·&nbsp;
[Cambios](https://github.com/akadeepesh/contextzip/blob/main/CHANGELOG.md)

🌐 [English](https://github.com/akadeepesh/contextzip/blob/main/README.md) · [简体中文](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.zh-CN.md) · [日本語](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ja.md) · [한국어](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ko.md) · **Español** · [Português](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.pt-BR.md) · [Русский](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ru.md)

</div>

> [!NOTE]
> Esta es una traducción del README en inglés y puede ir un poco por detrás. Si algo no coincide, manda la [versión en inglés](https://github.com/akadeepesh/contextzip/blob/main/README.md). Los comandos y la salida de la terminal se dejan en inglés.

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/readme-demo.svg" width="100%" alt="Tres pasos. Empaquetar: cz analiza 37.949 archivos y empaqueta los 62 que importan. Pegar: adjunta el ZIP en un chat de IA y recibe un ZIP con cambios. Aplicar: cz apply los fusiona en tu proyecto y conserva tus propios cambios.">
</p>

```bash
pip install contextzip      # or: npm i -g @contextzip/cli  ·  brew install akadeepesh/tap/contextzip
cz                          # zip the right files and put the ZIP on your clipboard
cz apply                # write the AI's reply back into your project
```

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/contextzip-demo.gif" width="100%" alt="Demo en la terminal: cz empaqueta 10 archivos de una app Vite + FastAPI y deja fuera 2.411 (node_modules, .git, .env). Cuando la IA responde, cz apply escribe 3 archivos y fusiona backend/main.py con el cambio del propio usuario.">
</p>

<p align="center">
  ¿No quieres instalar nada? <a href="https://www.contextzipcli.com/?utm_source=github">Arrastra una carpeta a contextzipcli.com</a>. Se empaqueta en tu navegador y nunca se sube.<br>
  <a href="https://youtu.be/9FnYfyB3qd8">▶ Mira el ciclo completo en 72 segundos</a>
</p>

---

## Por qué

Cada sesión de programación con IA en un chat web empieza igual: buscar los archivos relevantes, dejar fuera `node_modules` a mano, comprimir, subir. Luego viene lo lento: copiar los cambios de la IA archivo por archivo en las carpetas correctas y rezar para no haber pisado algo que cambiaste mientras tanto.

contextzip hace las dos direcciones.

| | |
|---|---|
| **Conoce tu stack** | 62 lenguajes y frameworks, de Next.js, Django y Spring Boot a .NET, Laravel, Flutter y C++. Cada uno trae sus propias reglas sobre qué dejar fuera, y los monorepos reciben todas las que apliquen. |
| **Deja fuera el ruido** | Dependencias, salida de compilación, cachés, lockfiles, binarios y todo lo que esté en tu `.gitignore`. En el repositorio de la web de este proyecto son 37.887 de 37.949 archivos. |
| **Nunca envía secretos** | `.env`, claves privadas, credenciales de la nube y el estado de Terraform se quedan fuera. Si incluyes un `.env` a propósito, se conservan sus claves y cada valor pasa a ser `[REDACTED]`. |
| **Se pega como archivo** | El ZIP va al portapapeles como un archivo real, con sus carpetas intactas. Ctrl+V en Claude, ChatGPT o Gemini lo adjunta. |
| **Trae los cambios de vuelta** | `cz apply` encuentra dónde va cada archivo devuelto y hace una fusión de tres vías contra una instantánea de lo que enviaste. Los conflictos y los archivos cortados esperan tu decisión. |
| **Se queda en tu máquina** | Sin telemetría. Empaquetar y aplicar no hacen ninguna petición de red. |

## Cómo se compara

Otras herramientas convierten un repositorio en un único archivo de texto para que una IA lo lea. contextzip envía los archivos reales, y su trabajo principal es el camino de vuelta.

| | contextzip | [repomix](https://github.com/yamadashy/repomix) | [gitingest](https://github.com/coderamp-labs/gitingest) | [code2prompt](https://github.com/mufeedvh/code2prompt) |
|---|---|---|---|---|
| Salida | ZIP con los archivos reales | Un archivo de texto (XML, Markdown, JSON) | Un resumen de texto | Un prompt con plantilla |
| Aplica los cambios de la IA | **Sí**, fusión de tres vías | No | No | No |
| Respuesta a un repo como pull request | **Sí** | No | No | No |
| Qué deja fuera | Reglas para 62 stacks, más `.gitignore` | Una lista por defecto, más `.gitignore` | `.gitignore` y tus patrones | `.gitignore` y tus globs |
| Secretos | Excluidos, o censurados si se incluyen | Omite los archivos sospechosos | No se menciona en su documentación | No se menciona en su documentación |
| Repos remotos sin clonar | GitHub, GitLab, Bitbucket | GitHub | GitHub | No se menciona en su documentación |
| Funciona en | Terminal, navegador, VS Code, MCP | Terminal, navegador, MCP | Terminal, navegador | Terminal, MCP |

Si solo quieres que una IA *lea* un repositorio, cualquiera sirve, y un único archivo de texto se puede pegar en más sitios que un ZIP. repomix además puede comprimir el código a sus firmas, algo que contextzip todavía no hace. Si quieres los cambios de la IA de vuelta en tu código, para eso está contextzip.

<sub>Las demás columnas salen de la documentación de cada proyecto a octubre de 2026. <a href="https://github.com/akadeepesh/contextzip/issues/new/choose">Se agradecen las correcciones.</a></sub>

## Instalación

```bash
pip install contextzip                    # Python 3.9+   (also: pipx install, uv tool install)
npm install -g @contextzip/cli            # no Python needed, any OS
brew install akadeepesh/tap/contextzip    # macOS, Linux
```

Todos los métodos instalan dos comandos que hacen lo mismo: `contextzip` y el más corto `cz`. Para actualizar más adelante, ejecuta `contextzip update`.

**Autocompletado con Tab:** `cz completions --install` lo configura para tu shell (bash, zsh, fish o PowerShell), para ambos nombres. Abre una terminal nueva y `cz ap<Tab>` se completa como `cz apply`. Si algo no funciona, `cz doctor` revisa la instalación.

<details>
<summary><b>Más formas de instalar</b>: Scoop, descarga directa, VS Code, MCP, o probar sin instalar</summary>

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

- **Descarga directa:** baja un archivo de la [última versión](https://github.com/akadeepesh/contextzip/releases/latest), descomprímelo y añade la carpeta `contextzip` a tu PATH. Hay builds para Windows x64, macOS (Apple Silicon e Intel) y Linux x64/arm64 (glibc 2.35 o posterior).
- **VS Code:** instala [contextzip desde el Marketplace](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip), o ejecuta `code --install-extension contextzip.contextzip`. Incluye la CLI.
- **Agentes de IA:** `pip install "contextzip[mcp]"` y registra `contextzip mcp` como servidor MCP (Python 3.10+).
- **Sin instalar:** [contextzipcli.com](https://www.contextzipcli.com/?utm_source=github).

</details>

<details>
<summary><b>"<code>cz</code> is not recognized" / "command not found"</b></summary>

<br>

pip instaló contextzip, pero puso el comando `cz` en una carpeta donde tu terminal no busca. Es habitual con Python de Microsoft Store en Windows y con `pip install --user` en macOS y Linux. Python en sí siempre funciona, así que deja que contextzip arregle el PATH:

```bash
python -m contextzip setup-path     # macOS / Linux: python3 -m contextzip setup-path
```

En Windows añade la carpeta a tu PATH de usuario (sin permisos de administrador). En macOS y Linux añade una línea al archivo de inicio de tu shell. Abre una terminal nueva y `cz` funcionará. Hasta entonces, `python -m contextzip` hace todo lo que hace `cz`. Si instalaste con pipx, ejecuta `pipx ensurepath`; con uv, `uv tool update-shell`.

</details>

## Inicio rápido

```bash
cd ~/projects/my-app
cz
```

No hace falta ninguna opción. contextzip detecta tu framework, deja fuera el ruido, escribe `codebase.zip` y lo copia al portapapeles:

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

En una tubería o en CI, y con `--plain`, la misma ejecución imprime una línea de texto simple por paso. Pega el ZIP en tu herramienta de IA, pide lo que quieras y, cuando te devuelva archivos:

```bash
cz apply
```

Los comandos que más usarás:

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

## Aplicar los cambios de la IA

```bash
cz apply              # picks up a ZIP from .contextzip/inbox/
cz apply fix.zip      # or point at one directly
cz apply --dry-run    # preview without writing anything
```

Las herramientas de IA devuelven ZIPs de todas las formas: envueltos en una carpeta extra, relativos a una subcarpeta, aplanados, con separadores de Windows. `apply` encuentra igualmente el sitio real de cada archivo en tu proyecto.

Cada ZIP que crea contextzip se guarda como una **instantánea** local (nunca se sube). Cuando llega una respuesta, se comparan tres versiones de cada archivo: lo que enviaste, lo que hay ahora en disco y lo que volvió.

| Estado | Significado | Por defecto |
|---|---|---|
| **New** / **Modified** | Archivo nuevo, o solo lo cambió la IA | Se escribe |
| **Merged** | Ambos lo cambiaron, en sitios distintos | Se escribe (fusión de tres vías) |
| **Unchanged** | Ya coincide, incluidos cambios que ya aplicaste | Se omite |
| **Conflict** | Ambos cambiaron las mismas líneas o líneas vecinas | Decides tú |
| **Partial** | La IA devolvió un archivo recortado (`// ... rest unchanged`) | Decides tú |
| **Moved** | La IA lo movió o renombró | Se escribe en la ruta nueva; el archivo antiguo se conserva salvo que digas lo contrario |
| **Drifted** / **Deleted** / **Untracked** / **Ambiguous** / **Delete requested** | No se puede aplicar con seguridad sin ti | Decides tú |

Cuando algo necesita una decisión, eliges: aplicar ahora los cambios seguros, revisarlos lado a lado en el navegador (`--review`), resolverlos en el editor de fusión de VS Code (`--editor`) o aplicarlo todo. Los finales de línea nunca cuentan como cambio, los secretos censurados nunca se sobrescriben con marcadores y los archivos solo se eliminan con tu permiso explícito.

Cada ZIP incluye además un breve `CONTEXTZIP.md` que le dice a la IA cómo responder para que la respuesta se aplique limpiamente: archivos completos, mismas rutas, movimientos y eliminaciones listados.

## Secretos

Los archivos secretos se excluyen de todos los proyectos, sea cual sea su stack: `.env` y `.env.*`, `*.pem`, `*.key`, keystores, claves privadas SSH, `.npmrc`, `.netrc`, archivos de credenciales de la nube, kubeconfigs y estado de Terraform.

Cuando la IA necesita ver qué ajustes existen, incluye el archivo a propósito. Se conservan las claves y los comentarios; los valores no:

```bash
# .env on disk                          # .env in the ZIP
DATABASE_URL=postgres://u:pw@db/app     DATABASE_URL=[REDACTED]
export API_KEY="sk-live-…"  # prod      export API_KEY="[REDACTED]"  # prod
```

`application.properties` y `application.yml` de Spring Boot siempre se censuran igual, porque son configuración que la IA necesita y suelen contener contraseñas reales:

```bash
# application.properties on disk                       # in the ZIP
spring.datasource.url=jdbc:postgresql://app:pw@db/app   spring.datasource.url=jdbc:postgresql://app:[REDACTED]@db/app
spring.datasource.password=hunter2                      spring.datasource.password=[REDACTED]
jwt.secret=${JWT_SECRET:dev-secret}                     jwt.secret=${JWT_SECRET:[REDACTED]}
```

Cuando el archivo vuelve, `apply` conserva tus valores reales. Con `limits.redact_secrets: true` también se ocultan claves de API, tokens y bloques de claves privadas escritos directamente en archivos normales. Antes de compartir un proyecto sensible, `cz --dry-run --verbose` muestra exactamente qué entrará.

## Stacks

contextzip reconoce un stack por sus archivos marcadores (`package.json`, `pyproject.toml`, `pom.xml`, `*.csproj`, `composer.json`, `pubspec.yaml`, `Cargo.toml`, `go.mod`) y las dependencias que listan. Mira un par de niveles hacia abajo y lee los archivos de workspace, así que un monorepo con un frontend en React y un backend en Spring Boot recibe ambos conjuntos de reglas. Una carpeta de scripts sin archivo de proyecto se reconoce por sus tipos de archivo.

| Ecosistema | Frameworks reconocidos | Ejemplos de lo que se excluye |
|---|---|---|
| **JavaScript / TypeScript** | Next.js, Nuxt, SvelteKit, Astro, Remix, Gatsby, Angular, Vue, Svelte, Vite, NestJS, Expo, React Native, Electron, Tauri, Bun, Deno | `node_modules/`, `.next/`, `.nuxt/`, `.svelte-kit/`, `dist/`, `coverage/`, lockfiles, `*.min.js` |
| **Python** | Django, FastAPI, Flask, Jupyter | `__pycache__/`, `.venv/`, `*.pyc`, `.pytest_cache/`, `*.egg-info/`, pesos de modelos |
| **Java / Kotlin / Scala / Clojure** | Spring Boot, Android | `target/`, `build/`, `.gradle/`, `*.class`, `*.jar`, wrappers de compilación, archivos del IDE |
| **C# / .NET** | Unity | `bin/`, `obj/`, `.vs/`, `*.nupkg`; en Unity: `Library/`, `*.meta`, escenas y prefabs |
| **PHP** | Laravel, Symfony, WordPress | `vendor/`, `composer.lock`, `storage/framework/`, `var/`, el núcleo de WordPress y `wp-config.php` |
| **Swift / Dart** | Xcode, SwiftPM, CocoaPods, Flutter | `.build/`, `DerivedData/`, `Pods/`, `*.pbxproj`, `.dart_tool/`, `*.g.dart` |
| **C / C++** | CMake, Meson, Autotools, MSBuild, Bazel | `build/`, `cmake-build-*/`, `CMakeCache.txt`, `*.o`, `*.obj`, `bazel-*/` |
| **Rust, Go, Zig, Nim** | | `target/`, `Cargo.lock`, `vendor/`, `go.sum`, `zig-out/` |
| **Ruby** | Rails, Jekyll | `vendor/bundle/`, `tmp/`, `log/`, `storage/`, `_site/` |
| **Elixir / Erlang** | Phoenix | `_build/`, `deps/`, `mix.lock`, `*.beam` |
| **Haskell, OCaml, R, Julia, Lua, Perl** | | `dist-newstyle/`, `_build/`, `renv/library/`, `Manifest.toml` |
| **Otros** | Terraform, Foundry, Hardhat, Godot, Unreal Engine, Hugo | `*.tfvars`, `.terraform.lock.hcl`, `out/`, `artifacts/`, `.godot/`, `Intermediate/` |

`cz stacks` lista los 62, y `cz stacks laravel` muestra todo lo que deja fuera uno de ellos. ¿Falta el tuyo? [Pídelo](https://www.contextzipcli.com/request-language?utm_source=github) o [añádelo](https://github.com/akadeepesh/contextzip/blob/main/CONTRIBUTING.md#adding-a-new-language-or-framework): una entrada en una tabla y un caso de prueba.

## Más formas de usarlo

### En el navegador

[contextzipcli.com](https://www.contextzipcli.com/?utm_source=github) ejecuta el mismo código que la CLI, dentro de la página.

- **Arrastra una carpeta** y se empaqueta localmente. Tus archivos nunca salen de tu máquina.
- **Pega el enlace de un repo** para empaquetar un repositorio público. Atajo: pon `contextzipcli.com/` delante de la URL del repo, como en `contextzipcli.com/github.com/user/repo`.
- **Aplica la respuesta de la IA** a tu carpeta (Chrome y Edge): elige la carpeta y el ZIP, revisa el plan y los cambios seguros se escriben por ti.

### Un repositorio, sin clonarlo

```bash
cz github.com/pallets/click
cz https://github.com/pallets/click/tree/main/src     # one branch, one folder
cz gh:you/private-repo --ref dev
cz gitlab.com/group/project                           # or gl:group/project
cz bitbucket.org/team/repo                            # or bb:team/repo
```

contextzip descarga un commit a través de la API del servicio y lo empaqueta como cualquier otro proyecto. Los repos privados usan `GITHUB_TOKEN` (o tu sesión de `gh`), `GITLAB_TOKEN` o `BITBUCKET_TOKEN`; un token solo se envía a su propio servicio. Para un repo de GitHub, `cz apply reply.zip --pr` hace commit de los cambios de la IA y **abre un pull request**, haciendo fork primero si no puedes hacer push.

### Extensión de VS Code

[contextzip para VS Code](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip) incluye la CLI, así que funciona sin Python. Empaqueta el proyecto, una selección, tus cambios de git o un repo de GitHub desde el menú contextual del Explorador. Cuando llega a Descargas un ZIP de una IA, la extensión ofrece aplicarlo: el estado de cada archivo aparece en la vista **AI Changes**, los cambios seguros se aplican en un paso y los conflictos se abren en el editor de fusión de tres vías.

### Servidor MCP para agentes de IA

```bash
pip install "contextzip[mcp]"      # Python 3.10+
```

```json
{"mcpServers": {"contextzip": {"command": "contextzip", "args": ["mcp"]}}}
```

Un agente puede entonces empaquetar un proyecto o un repositorio, previsualizar y aplicar una respuesta, listar instantáneas y abrir un pull request. Consulta [CLI.md](https://github.com/akadeepesh/contextzip/blob/main/CLI.md#contextzip-mcp) para ver todas las herramientas.

### Elige los archivos para una tarea

```bash
cz --prompt "add rate limiting to the login endpoint"
```

Describe la tarea y contextzip busca sus palabras en tus archivos y empaqueta los que mejor encajan, hasta 10. La búsqueda se hace en tu equipo, no necesita clave de API y no envía nada. El ZIP también lleva un `prompt.txt` que describe la tarea, y `--dry-run` muestra qué archivos elegiría y por qué.

Por defecto compara palabras, así que usa las de tu código: "rate limit the login view" funciona mejor que "stop people guessing passwords". Para que también encuentre archivos por su significado, y "sign in" encuentre `authenticate`, activa la búsqueda inteligente:

```bash
cz config --smart-search      # una descarga de 32 MB; después funciona sin conexión
```

La búsqueda inteligente también se ejecuta en tu equipo. Con pip necesita además numpy: `pip install "contextzip[search]"`.

Si tienes configurada una clave de API de Gemini, [Gemini](https://ai.google.dev/) elige los archivos en su lugar. Recibe las **rutas y tamaños** de los archivos, tu prompt y el stack detectado, nunca su contenido. Pon `"provider": "local"` dentro de `"ai"` para buscar siempre en tu equipo.

### Elige los archivos a mano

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

Un árbol a pantalla completa en la terminal: marca archivos y carpetas con la barra espaciadora (o el ratón), filtra con `/` y observa cómo cambian el total de tokens y el encaje en cada modelo. Enter empaqueta exactamente lo marcado; `w` lo guarda como predeterminado del proyecto. Marcar una carpeta nunca arrastra lo que las reglas o `.gitignore` dejan fuera (`node_modules/`, `.env`); marca ese archivo directamente para incluirlo, y los archivos secretos se siguen censurando. `cz include` y `cz exclude` sin nada detrás también lo abren.

O configura qué incluir y excluir en una pestaña del navegador:

```bash
cz config --ui
```

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/config-ui.png" width="820" alt="La interfaz de configuración: un panel indica que 4,4 MB de este ZIP probablemente no son código y ofrece dejar fuera archivos grandes, PDF, archivos de bases de datos y más; debajo, un árbol de casillas del proyecto con número de archivos y tamaño por carpeta.">
</p>

Una pestaña local del navegador donde marcas lo que va en el ZIP. Muestra el tamaño de cada carpeta, señala lo que probablemente no es código y guarda tus elecciones en `.contextzip/config.json`. El servidor solo escucha en `127.0.0.1`, necesita un token de sesión de un solo uso y se apaga solo cuando terminas.

### Empaqueta en el momento en que algo falla

```bash
cz watch -- npm run dev
```

contextzip ejecuta tu comando y vigila su salida. Cuando aparece un stack trace (reconoce errores de Python, Node.js y Java/Kotlin), pulsa `D` para obtener un ZIP con el error, un prompt listo y los archivos fuente mencionados en la traza.

## Referencia de comandos

| Comando | Qué hace |
|---|---|
| `cz` | Detecta el stack, deja fuera el ruido y empaqueta el proyecto |
| `cz pick` | Elige archivos en un árbol en la terminal, con totales de tokens en vivo |
| `cz include PATH…` | Empaqueta **solo** estas rutas |
| `cz exclude PATTERN…` | Empaqueta todo **excepto** estos patrones |
| `cz --git-changes` | Empaqueta solo archivos modificados, preparados y sin seguimiento |
| `cz --prompt "task"` | Empaqueta solo los archivos que necesita una tarea |
| `cz tokens [PATH…]` | Muestra dónde están los tokens y si cabe en Claude, ChatGPT y Gemini |
| `cz github.com/user/repo` | Empaqueta un repositorio de GitHub, GitLab o Bitbucket sin clonarlo |
| `cz apply [ZIP]` | Escribe en tu proyecto, de forma segura, un ZIP devuelto por la IA |
| `cz apply ZIP --pr` | Envía la respuesta de una IA a un repo de GitHub como pull request |
| `cz snapshots` | Lista lo que has enviado, para fusionar las respuestas con ello |
| `cz init` | Prepara un proyecto: ve qué se empaquetaría y guarda los valores por defecto |
| `cz stacks` | Lista los lenguajes y frameworks que reconoce contextzip |
| `cz doctor` | Comprueba que todo funciona en esta máquina |
| `cz completions --install` | Autocompletado con Tab para bash, zsh, fish o PowerShell |
| `cz watch -- COMMAND` | Ejecuta un comando y empaqueta contexto de depuración cuando aparece un error |
| `cz config …` | Búsqueda inteligente, ubicación del workspace, la clave opcional de Gemini y la interfaz visual de configuración |
| `cz mcp` | Ejecuta el servidor MCP para agentes de IA |
| `cz update` | Actualiza a la última versión |
| `cz setup-path` | Pone `cz` en tu PATH cuando pip no lo hizo |

<details>
<summary><b>Opciones de ejecución</b> (funcionan con <code>cz</code>, <code>include</code> y <code>exclude</code>)</summary>

<br>

| Opción | Corta | Descripción |
|---|---|---|
| `--include PATH` | `-i` | Incluye solo archivos bajo estas rutas. Nombrar una ruta excluida (como `.env`) la recupera. Repetible. |
| `--exclude PATTERN` | `-e` | Patrones de exclusión adicionales (sintaxis de gitignore). Repetible. |
| `--prompt TEXT` | `-p` | Empaqueta solo los archivos que necesita esta tarea. |
| `--git-changes` | | Incluye solo los archivos que git marca como cambiados. |
| `--dry-run` | `-n` | Muestra qué se incluiría sin crear el ZIP. |
| `--output FILE` | `-o` | Escribe el ZIP en esta ruta exacta. |
| `--no-clipboard` | | No copia el ZIP al portapapeles. |
| `--no-gitignore` | | Ignora `.gitignore` y usa solo las reglas integradas. |
| `--verbose` | `-v` | Lista cada archivo incluido y excluido. |
| `--here` | | Empaqueta solo la carpeta en la que estás. |
| `--from REPO` | | Empaqueta un repositorio remoto (o pon el repo primero: `cz github.com/user/repo`). |
| `--ref REF` | | Rama, tag o commit para `--from`. |
| `--max-tokens N` | | Un presupuesto de tokens (`150k`, `1.5m`). Si se supera, no se escribe nada. |
| `--trim` | | Con presupuesto: deja fuera archivos generados, datos, tests y documentación, en ese orden, hasta que quepa. |
| `--for MODEL` | | Muestra si el ZIP cabe en este modelo: `claude`, `chatgpt` o `gemini`. Repetible. Por defecto: todos. |
| `--plain` | | Una línea por paso, sin barras ni color. Es también lo que obtienes al redirigir la salida. |
| `--json` | | Imprime un objeto JSON en lugar de la salida de terminal, para editores y scripts. |

</details>

Todos los comandos admiten `-h`. Para cada opción de cada subcomando, consulta **[CLI.md](https://github.com/akadeepesh/contextzip/blob/main/CLI.md)** o la [referencia en línea](https://www.contextzipcli.com/docs/cli?utm_source=github).

## Configuración

Los dos archivos de configuración son opcionales. Los ajustes por proyecto están en `.contextzip/config.json`; edítalo a mano o con `cz config --ui`.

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

`.contextzip/` está ignorado por git por defecto. Para compartir estos ajustes con tu equipo, haz commit del archivo explícitamente: `git add -f .contextzip/config.json`. Tu clave de API de Gemini y tus valores personales viven fuera del proyecto (`~/.config/contextzip/` o `%APPDATA%\contextzip\`), así que nunca se suben. La guía completa está en [contextzipcli.com/docs/configuration](https://www.contextzipcli.com/docs/configuration?utm_source=github).

### Qué regla gana

Cuando discrepan, gana la fuente más específica:

1. **El comando que escribiste.** `exclude` / `--exclude` siempre deja fuera un archivo. `include` / `--include` acota la ejecución, y un archivo o carpeta que nombres se incluye aunque sea un `.env`, esté en `.gitignore` o lo excluya la configuración.
2. **La configuración del proyecto:** `always_include`, luego `always_exclude`.
3. **Tu `.gitignore`.** Un `!pattern` ahí recupera un archivo que las reglas integradas dejarían fuera, como `!.env.example`.
4. **Las reglas integradas** del stack detectado.

Incluir una carpeta es acotar, no anular: `cz include src/` sigue dejando fuera `src/.env` y lo que `.gitignore` ignore dentro de `src/`. Nombra el archivo en sí para incluirlo. Un archivo secreto que acabe en el ZIP, por cualquiera de estas vías, tiene sus valores censurados.

<details>
<summary><b>Qué se excluye siempre</b></summary>

<br>

Esto se aplica a **todos** los proyectos, sea cual sea su stack, y también en modo `--git-changes`:

- **Secretos y credenciales:** `.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `*.keystore`, `*.ppk`, claves privadas SSH (`id_rsa`, `id_ed25519`, …), `.npmrc`, `.netrc`, `.pypirc`, `.pgpass`, configuración de autenticación de Docker, `.aws/credentials`, cuentas de servicio y archivos `*credentials*.json`, kubeconfigs
- **Estado de infraestructura:** `*.tfstate`, `.terraform/`
- **Control de versiones y editores:** `.git/`, `.svn/`, `.hg/`, `.vscode/`, `.idea/`, archivos swap, `.DS_Store`
- **Logs, cachés y temporales:** `*.log`, `logs/`, `.cache/`, `tmp/`, `*.tmp`, `*.bak`
- **Binarios y multimedia:** ejecutables, librerías compartidas, imágenes, vídeo, audio, fuentes y archivos comprimidos
- **Archivos estándar del proyecto:** `CHANGELOG`, `LICENSE`, `CONTRIBUTING`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, plantillas de issues/PR de GitHub

Para recuperar uno, nómbralo con `cz include .env`, añádelo a `always_include`, márcalo en `cz config --ui` o quítalo de los ignorados en `.gitignore` (`!.env.example`).

</details>

<details>
<summary><b>Dónde van los archivos</b></summary>

<br>

contextzip guarda todo en una carpeta `.contextzip/` en la raíz de git (cámbialo con `cz config --set-workspace`):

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

Las salidas antiguas se limpian solas: `output/` conserva el último ZIP de cada modo y `snapshots/` conserva las 10 más recientes o las de menos de 14 días, y nunca una que esté esperando una respuesta del inbox.

</details>

## API de Python

contextzip también es una librería. Las funciones se comportan como la CLI, pero devuelven objetos de Python normales y lanzan excepciones en lugar de imprimir.

```python
from contextzip import get_files, get_git_changes, create_zip, apply_zip, fetch_remote

collection = get_files(include=["src/"], exclude=["*.log"])   # filtered like the CLI
pkg = create_zip(get_git_changes(), output="/tmp/changes.zip")
print(f"Packed {pkg.file_count} files → {pkg.zip_path}")

repo = fetch_remote("github.com/pallets/click")               # a repository, without cloning it
pkg = create_zip(get_files(repo.project_dir), output=repo.zip_path)
```

Todas las excepciones heredan de `ContextzipError`. Las firmas completas están en la [referencia de la API](https://www.contextzipcli.com/docs/cli?utm_source=github#python-api).

## Privacidad y seguridad

- **Local por defecto.** Empaquetar, `apply`, `watch` y la interfaz de configuración nunca hacen peticiones de red.
- **El uso de red es opcional.** Solo lo usan: `--prompt` si tienes una clave de Gemini (envía rutas, tamaños, tu prompt y el stack detectado, nunca el contenido de los archivos), `cz config --smart-search` (descarga un modelo de Hugging Face una sola vez), empaquetar un repo remoto (lo descarga de su servicio), `apply --pr` (sube los archivos modificados a GitHub y abre un pull request) y `cz update` o `cz doctor --online` (preguntan a PyPI por el número de la última versión).
- **Sin telemetría.** No se recopila ni se envía nada.
- **Los secretos se excluyen o se censuran.** Ver [Secretos](#secretos).

¿Encontraste una vulnerabilidad? Sigue [SECURITY.md](https://github.com/akadeepesh/contextzip/blob/main/SECURITY.md) y repórtala en privado.

## Plataformas

| | Windows | macOS | Linux |
|---|---|---|---|
| Empaquetado, `apply`, configuración | ✅ | ✅ | ✅ |
| ZIP copiado al portapapeles como archivo | ✅ nativo | ✅ vía Finder | ✅ X11 (funciona bajo XWayland), `wl-copy` o `xclip` |
| `cz watch` | ✅ | ✅ | ✅ |
| Build independiente (sin Python) | ✅ x64 | ✅ Apple Silicon e Intel | ✅ x64 y arm64, glibc 2.35+ |

Si no se puede usar el portapapeles, contextzip abre la carpeta de salida con el ZIP seleccionado y te explica por qué.

## Contribuir

Las contribuciones son bienvenidas, sobre todo **nuevos lenguajes y frameworks**: una entrada en `contextzip/stacks.py`, una lista `PATTERNS` y un caso de prueba. [CONTRIBUTING.md](https://github.com/akadeepesh/contextzip/blob/main/CONTRIBUTING.md) lo explica paso a paso. ¿No te apetece escribir código? [Pide una función](https://www.contextzipcli.com/request-feature?utm_source=github) o [pide tu lenguaje](https://www.contextzipcli.com/request-language?utm_source=github); ambas peticiones se convierten en issues de GitHub ordenados por 👍.

```bash
git clone https://github.com/akadeepesh/contextzip
cd contextzip
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e . pytest
python -m pytest
```

Si contextzip te ahorra tiempo, una ⭐ ayuda a que otras personas lo encuentren.

## Licencia

[MIT](https://github.com/akadeepesh/contextzip/blob/main/LICENSE) © Deepesh

<p align="center"><sub>
  Hecho por <a href="https://akadeepesh.com?ref=github">Deepesh Kumar</a>. Creo herramientas de automatización como esta para equipos: <a href="https://akadeepesh.com?ref=github">contáctame</a>.
</sub></p>
