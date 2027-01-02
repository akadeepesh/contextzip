<div align="center">

<img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/logo.svg" width="72" height="72" alt="">

# contextzip

### Seu código inteiro num chat de IA gratuito. As alterações de volta no projeto.

Sem plano pago, sem agente de programação, sem chave de API.<br>
Um comando compacta os arquivos certos para o ChatGPT, Claude ou Gemini gratuitos.<br>
Outro grava a resposta da IA no seu projeto, sem perder as suas próprias edições.

[![PyPI](https://img.shields.io/pypi/v/contextzip?color=3fb950&label=pypi)](https://pypi.org/project/contextzip/)
[![npm](https://img.shields.io/npm/v/@contextzip/cli?color=3fb950&label=npm)](https://www.npmjs.com/package/@contextzip/cli)
[![VS Code](https://img.shields.io/badge/vs%20code-extension-3fb950)](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip)
[![Tests](https://img.shields.io/github/actions/workflow/status/akadeepesh/contextzip/tests.yml?branch=main&label=tests)](https://github.com/akadeepesh/contextzip/actions/workflows/tests.yml)
[![Downloads](https://static.pepy.tech/personalized-badge/contextzip?period=total&units=INTERNATIONAL_SYSTEM&left_color=GREY&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/contextzip)
[![License: MIT](https://img.shields.io/badge/license-MIT-3fb950.svg)](https://github.com/akadeepesh/contextzip/blob/main/LICENSE)
[![akadeepesh/contextzip MCP server](https://glama.ai/mcp/servers/akadeepesh/contextzip/badges/score.svg)](https://glama.ai/mcp/servers/akadeepesh/contextzip)

**[Experimente no navegador](https://www.contextzipcli.com/?utm_source=github)** &nbsp;·&nbsp;
[Documentação](https://www.contextzipcli.com/docs/getting-started?utm_source=github) &nbsp;·&nbsp;
[Referência da CLI](https://github.com/akadeepesh/contextzip/blob/main/CLI.md) &nbsp;·&nbsp;
[Changelog](https://github.com/akadeepesh/contextzip/blob/main/CHANGELOG.md)

🌐 [English](https://github.com/akadeepesh/contextzip/blob/main/README.md) · [简体中文](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.zh-CN.md) · [日本語](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ja.md) · [한국어](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ko.md) · [Español](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.es.md) · **Português** · [Русский](https://github.com/akadeepesh/contextzip/blob/main/docs/i18n/README.ru.md)

</div>

> [!NOTE]
> Esta é uma tradução do README em inglês e pode estar um pouco atrasada. Em caso de divergência, vale a [versão em inglês](https://github.com/akadeepesh/contextzip/blob/main/README.md). Comandos e saída do terminal ficam em inglês.

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/readme-demo.svg" width="100%" alt="Três passos. Empacotar: o cz varre 37.949 arquivos e empacota os 62 que importam. Colar: anexe o ZIP num chat de IA e receba um ZIP com as alterações. Aplicar: o cz apply mescla tudo no seu projeto e mantém as suas próprias edições.">
</p>

```bash
pip install contextzip      # or: npm i -g @contextzip/cli  ·  brew install akadeepesh/tap/contextzip
cz                          # zip the right files and put the ZIP on your clipboard
cz apply                # write the AI's reply back into your project
```

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/contextzip-demo.gif" width="100%" alt="Demonstração no terminal: o cz empacota 10 arquivos de um app Vite + FastAPI e deixa de fora 2.411 (node_modules, .git, .env). Depois da resposta da IA, o cz apply grava 3 arquivos e mescla backend/main.py com a edição do próprio usuário.">
</p>

<p align="center">
  Não quer instalar nada? <a href="https://www.contextzipcli.com/?utm_source=github">Arraste uma pasta para contextzipcli.com</a>. Ela é empacotada no seu navegador e nunca enviada.<br>
  <a href="https://youtu.be/9FnYfyB3qd8">▶ Veja o ciclo completo em 72 segundos</a>
</p>

---

## Por quê

Toda sessão de programação com IA num chat web começa igual: caçar os arquivos relevantes, tirar o `node_modules` na mão, compactar, enviar. Depois vem a parte lenta: copiar as edições da IA arquivo por arquivo para as pastas certas e torcer para não ter sobrescrito algo que você mudou nesse meio-tempo.

O contextzip faz os dois sentidos.

| | |
|---|---|
| **Conhece o seu stack** | 62 linguagens e frameworks, de Next.js, Django e Spring Boot a .NET, Laravel, Flutter e C++. Cada um traz as próprias regras do que deixar de fora, e monorepos recebem todas as que se aplicam. |
| **Deixa o ruído de fora** | Dependências, saída de build, caches, lockfiles, binários e tudo que estiver no seu `.gitignore`. No repositório do site deste projeto, isso dá 37.887 de 37.949 arquivos. |
| **Nunca envia segredos** | `.env`, chaves privadas, credenciais de nuvem e estado do Terraform ficam de fora. Inclua um `.env` de propósito e as chaves são mantidas, enquanto cada valor vira `[REDACTED]`. |
| **Cola como arquivo** | O ZIP vai para a área de transferência como um arquivo de verdade, com as pastas intactas. Ctrl+V no Claude, ChatGPT ou Gemini anexa o arquivo. |
| **Traz as alterações de volta** | O `cz apply` descobre onde cada arquivo devolvido pertence e faz um merge de três vias com um snapshot do que você enviou. Conflitos e arquivos cortados esperam a sua decisão. |
| **Fica na sua máquina** | Sem telemetria. Empacotar e aplicar não fazem nenhuma requisição de rede. |

## Comparação

Outras ferramentas transformam um repositório num único arquivo de texto para a IA ler. O contextzip envia os arquivos reais, e o trabalho principal dele é o caminho de volta.

| | contextzip | [repomix](https://github.com/yamadashy/repomix) | [gitingest](https://github.com/coderamp-labs/gitingest) | [code2prompt](https://github.com/mufeedvh/code2prompt) |
|---|---|---|---|---|
| Saída | ZIP com os arquivos reais | Um arquivo de texto (XML, Markdown, JSON) | Um resumo em texto | Um prompt com template |
| Aplica as alterações da IA | **Sim**, merge de três vias | Não | Não | Não |
| Resposta a um repo como pull request | **Sim** | Não | Não | Não |
| O que deixa de fora | Regras para 62 stacks, mais `.gitignore` | Uma lista padrão, mais `.gitignore` | `.gitignore` e seus padrões | `.gitignore` e seus globs |
| Segredos | Excluídos, ou mascarados se incluídos | Arquivos suspeitos são pulados | Não consta na documentação | Não consta na documentação |
| Repos remotos sem clonar | GitHub, GitLab, Bitbucket | GitHub | GitHub | Não consta na documentação |
| Roda em | Terminal, navegador, VS Code, MCP | Terminal, navegador, MCP | Terminal, navegador | Terminal, MCP |

Se você só quer que uma IA *leia* um repositório, qualquer um serve, e um único arquivo de texto pode ser colado em mais lugares do que um ZIP. O repomix também consegue comprimir o código até as assinaturas, o que o contextzip ainda não faz. Se você quer as edições da IA de volta no seu código, é para isso que serve o contextzip.

<sub>As outras colunas vêm da documentação de cada projeto em outubro de 2026. <a href="https://github.com/akadeepesh/contextzip/issues/new/choose">Correções são bem-vindas.</a></sub>

## Instalação

```bash
pip install contextzip                    # Python 3.9+   (also: pipx install, uv tool install)
npm install -g @contextzip/cli            # no Python needed, any OS
brew install akadeepesh/tap/contextzip    # macOS, Linux
```

Todos os métodos instalam dois comandos que fazem a mesma coisa: `contextzip` e o mais curto `cz`. Para atualizar depois, rode `contextzip update`.

**Autocompletar com Tab:** `cz completions --install` configura para o seu shell (bash, zsh, fish ou PowerShell), para os dois nomes. Abra um terminal novo e `cz ap<Tab>` completa para `cz apply`. Se algo não funcionar, o `cz doctor` verifica a instalação.

<details>
<summary><b>Mais formas de instalar</b>: Scoop, download direto, VS Code, MCP, ou testar sem instalar</summary>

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

- **Download direto:** baixe um arquivo da [última release](https://github.com/akadeepesh/contextzip/releases/latest), descompacte e coloque a pasta `contextzip` no PATH. Há builds para Windows x64, macOS (Apple Silicon e Intel) e Linux x64/arm64 (glibc 2.35 ou mais recente).
- **VS Code:** instale o [contextzip pelo Marketplace](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip) ou rode `code --install-extension contextzip.contextzip`. A CLI já vem junto.
- **Agentes de IA:** `pip install "contextzip[mcp]"` e registre `contextzip mcp` como servidor MCP (Python 3.10+).
- **Sem instalar:** [contextzipcli.com](https://www.contextzipcli.com/?utm_source=github).

</details>

<details>
<summary><b>"<code>cz</code> is not recognized" / "command not found"</b></summary>

<br>

O pip instalou o contextzip, mas colocou o comando `cz` numa pasta onde o terminal não procura. Isso é comum com o Python da Microsoft Store no Windows e com `pip install --user` no macOS e no Linux. O Python em si sempre funciona, então deixe o contextzip arrumar o PATH:

```bash
python -m contextzip setup-path     # macOS / Linux: python3 -m contextzip setup-path
```

No Windows, isso adiciona a pasta ao PATH do usuário (sem precisar de administrador). No macOS e no Linux, adiciona uma linha ao arquivo de inicialização do shell. Abra um terminal novo e o `cz` funciona. Até lá, `python -m contextzip` faz tudo o que o `cz` faz. Se instalou com pipx, rode `pipx ensurepath`; com uv, `uv tool update-shell`.

</details>

## Primeiros passos

```bash
cd ~/projects/my-app
cz
```

Nenhuma opção é necessária. O contextzip detecta o seu framework, deixa o ruído de fora, grava `codebase.zip` e copia para a área de transferência:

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

Em pipe ou em CI, e com `--plain`, a mesma execução imprime uma linha simples por etapa. Cole o ZIP na sua ferramenta de IA, peça o que quiser e, quando ela devolver arquivos:

```bash
cz apply
```

Os comandos que você vai usar mais:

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

## Aplicando as alterações da IA

```bash
cz apply              # picks up a ZIP from .contextzip/inbox/
cz apply fix.zip      # or point at one directly
cz apply --dry-run    # preview without writing anything
```

As ferramentas de IA devolvem ZIPs de todo jeito: dentro de uma pasta extra, relativos a uma subpasta, achatados, com separadores do Windows. Mesmo assim, o `apply` encontra o lugar real de cada arquivo no seu projeto.

Todo ZIP que o contextzip cria é guardado como um **snapshot** local (nunca enviado). Quando a resposta chega, três versões de cada arquivo são comparadas: o que você enviou, o que está no disco agora e o que voltou.

| Status | Significado | Padrão |
|---|---|---|
| **New** / **Modified** | Arquivo novo, ou só a IA alterou | Gravado |
| **Merged** | Os dois alteraram, em lugares diferentes | Gravado (merge de três vias) |
| **Unchanged** | Já está igual, incluindo alterações que você já aplicou | Ignorado |
| **Conflict** | Os dois alteraram as mesmas linhas ou linhas vizinhas | Você decide |
| **Partial** | A IA devolveu um arquivo cortado (`// ... rest unchanged`) | Você decide |
| **Moved** | A IA moveu ou renomeou | Gravado no novo caminho; o arquivo antigo fica, a menos que você diga o contrário |
| **Drifted** / **Deleted** / **Untracked** / **Ambiguous** / **Delete requested** | Não dá para aplicar com segurança sem você | Você decide |

Quando algo precisa de decisão, você escolhe: aplicar agora as alterações seguras, revisar lado a lado no navegador (`--review`), resolver no editor de merge do VS Code (`--editor`) ou aplicar tudo. Fins de linha nunca contam como alteração, segredos mascarados nunca são sobrescritos por placeholders e arquivos só são removidos com o seu OK explícito.

Cada ZIP também leva um `CONTEXTZIP.md` curto dizendo à IA como responder para que a resposta se aplique sem problemas: arquivos completos, mesmos caminhos, movimentações e exclusões listadas.

## Segredos

Arquivos de segredos são excluídos de todo projeto, qualquer que seja o stack: `.env` e `.env.*`, `*.pem`, `*.key`, keystores, chaves privadas SSH, `.npmrc`, `.netrc`, arquivos de credenciais de nuvem, kubeconfigs e estado do Terraform.

Quando a IA precisa ver quais configurações existem, inclua o arquivo de propósito. Chaves e comentários são mantidos; os valores, não:

```bash
# .env on disk                          # .env in the ZIP
DATABASE_URL=postgres://u:pw@db/app     DATABASE_URL=[REDACTED]
export API_KEY="sk-live-…"  # prod      export API_KEY="[REDACTED]"  # prod
```

O `application.properties` e o `application.yml` do Spring Boot são sempre mascarados do mesmo jeito, porque são configurações de que a IA precisa e frequentemente guardam senhas reais:

```bash
# application.properties on disk                       # in the ZIP
spring.datasource.url=jdbc:postgresql://app:pw@db/app   spring.datasource.url=jdbc:postgresql://app:[REDACTED]@db/app
spring.datasource.password=hunter2                      spring.datasource.password=[REDACTED]
jwt.secret=${JWT_SECRET:dev-secret}                     jwt.secret=${JWT_SECRET:[REDACTED]}
```

Quando o arquivo volta, o `apply` mantém os seus valores reais. Defina `limits.redact_secrets: true` para mascarar também chaves de API, tokens e blocos de chave privada escritos direto em arquivos comuns. Antes de compartilhar um projeto sensível, `cz --dry-run --verbose` mostra exatamente o que vai entrar.

## Stacks

O contextzip reconhece um stack por arquivos marcadores (`package.json`, `pyproject.toml`, `pom.xml`, `*.csproj`, `composer.json`, `pubspec.yaml`, `Cargo.toml`, `go.mod`) e pelas dependências listadas neles. Ele olha alguns níveis abaixo e lê arquivos de workspace, então um monorepo com frontend em React e backend em Spring Boot recebe os dois conjuntos de regras. Uma pasta de scripts sem arquivo de projeto é reconhecida pelos tipos de arquivo.

| Ecossistema | Frameworks reconhecidos | Exemplos do que é excluído |
|---|---|---|
| **JavaScript / TypeScript** | Next.js, Nuxt, SvelteKit, Astro, Remix, Gatsby, Angular, Vue, Svelte, Vite, NestJS, Expo, React Native, Electron, Tauri, Bun, Deno | `node_modules/`, `.next/`, `.nuxt/`, `.svelte-kit/`, `dist/`, `coverage/`, lockfiles, `*.min.js` |
| **Python** | Django, FastAPI, Flask, Jupyter | `__pycache__/`, `.venv/`, `*.pyc`, `.pytest_cache/`, `*.egg-info/`, pesos de modelos |
| **Java / Kotlin / Scala / Clojure** | Spring Boot, Android | `target/`, `build/`, `.gradle/`, `*.class`, `*.jar`, wrappers de build, arquivos de IDE |
| **C# / .NET** | Unity | `bin/`, `obj/`, `.vs/`, `*.nupkg`; no Unity: `Library/`, `*.meta`, cenas e prefabs |
| **PHP** | Laravel, Symfony, WordPress | `vendor/`, `composer.lock`, `storage/framework/`, `var/`, o core do WordPress e `wp-config.php` |
| **Swift / Dart** | Xcode, SwiftPM, CocoaPods, Flutter | `.build/`, `DerivedData/`, `Pods/`, `*.pbxproj`, `.dart_tool/`, `*.g.dart` |
| **C / C++** | CMake, Meson, Autotools, MSBuild, Bazel | `build/`, `cmake-build-*/`, `CMakeCache.txt`, `*.o`, `*.obj`, `bazel-*/` |
| **Rust, Go, Zig, Nim** | | `target/`, `Cargo.lock`, `vendor/`, `go.sum`, `zig-out/` |
| **Ruby** | Rails, Jekyll | `vendor/bundle/`, `tmp/`, `log/`, `storage/`, `_site/` |
| **Elixir / Erlang** | Phoenix | `_build/`, `deps/`, `mix.lock`, `*.beam` |
| **Haskell, OCaml, R, Julia, Lua, Perl** | | `dist-newstyle/`, `_build/`, `renv/library/`, `Manifest.toml` |
| **Outros** | Terraform, Foundry, Hardhat, Godot, Unreal Engine, Hugo | `*.tfvars`, `.terraform.lock.hcl`, `out/`, `artifacts/`, `.godot/`, `Intermediate/` |

`cz stacks` lista os 62, e `cz stacks laravel` mostra tudo o que um deles deixa de fora. Falta o seu? [Peça](https://www.contextzipcli.com/request-language?utm_source=github) ou [adicione](https://github.com/akadeepesh/contextzip/blob/main/CONTRIBUTING.md#adding-a-new-language-or-framework): uma entrada numa tabela e um caso de teste.

## Outras formas de usar

### No navegador

O [contextzipcli.com](https://www.contextzipcli.com/?utm_source=github) roda o mesmo código da CLI, dentro da página.

- **Arraste uma pasta** e ela é empacotada localmente. Seus arquivos nunca saem da sua máquina.
- **Cole o link de um repo** para empacotar um repositório público. Atalho: coloque `contextzipcli.com/` antes da URL do repo, como em `contextzipcli.com/github.com/user/repo`.
- **Aplique a resposta da IA** na sua pasta (Chrome e Edge): escolha a pasta e o ZIP, revise o plano e as alterações seguras são gravadas para você.

### Um repositório, sem clonar

```bash
cz github.com/pallets/click
cz https://github.com/pallets/click/tree/main/src     # one branch, one folder
cz gh:you/private-repo --ref dev
cz gitlab.com/group/project                           # or gl:group/project
cz bitbucket.org/team/repo                            # or bb:team/repo
```

O contextzip baixa um commit pela API do serviço e empacota como qualquer outro projeto. Repos privados usam `GITHUB_TOKEN` (ou o seu login do `gh`), `GITLAB_TOKEN` ou `BITBUCKET_TOKEN`; um token só é enviado ao seu próprio serviço. Para um repo do GitHub, `cz apply reply.zip --pr` faz commit das alterações da IA e **abre um pull request**, fazendo fork antes se você não puder dar push.

### Extensão do VS Code

O [contextzip para VS Code](https://marketplace.visualstudio.com/items?itemName=contextzip.contextzip) já traz a CLI, então funciona sem Python. Empacote o projeto, uma seleção, suas alterações do git ou um repo do GitHub pelo menu de contexto do Explorer. Quando um ZIP da IA chega em Downloads, a extensão oferece aplicá-lo: o status de cada arquivo aparece na visão **AI Changes**, as alterações seguras são aplicadas num passo só e os conflitos abrem no editor de merge de três vias.

### Servidor MCP para agentes de IA

```bash
pip install "contextzip[mcp]"      # Python 3.10+
```

```json
{"mcpServers": {"contextzip": {"command": "contextzip", "args": ["mcp"]}}}
```

Um agente passa a poder empacotar um projeto ou repositório, pré-visualizar e aplicar uma resposta, listar snapshots e abrir um pull request. Veja todas as ferramentas em [CLI.md](https://github.com/akadeepesh/contextzip/blob/main/CLI.md#contextzip-mcp).

### Escolha os arquivos para uma tarefa

```bash
cz --prompt "add rate limiting to the login endpoint"
```

Descreva a tarefa e o contextzip procura as palavras dela nos seus arquivos e empacota os que mais combinam, até 10. A busca roda na sua máquina, não precisa de chave de API e não envia nada. O ZIP também ganha um `prompt.txt` descrevendo a tarefa, e `--dry-run` mostra quais arquivos ele escolheria e por quê.

Por padrão a busca compara palavras, então use as do seu código: "rate limit the login view" funciona melhor que "stop people guessing passwords". Para encontrar arquivos também pelo significado, de modo que "sign in" encontre `authenticate`, ative a busca inteligente:

```bash
cz config --smart-search      # um download de 32 MB; depois funciona offline
```

A busca inteligente também roda na sua máquina. Com pip ela também precisa do numpy: `pip install "contextzip[search]"`.

Se você tiver uma chave de API do Gemini configurada, o [Gemini](https://ai.google.dev/) escolhe os arquivos no lugar da busca. Ele recebe os **caminhos e tamanhos** dos arquivos, o seu prompt e a stack detectada, nunca o conteúdo. Defina `"provider": "local"` dentro de `"ai"` para sempre buscar na sua máquina.

### Escolha os arquivos na mão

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

Uma árvore em tela cheia no terminal: marque arquivos e pastas com a barra de espaço (ou o mouse), filtre com `/` e veja o total de tokens e o encaixe em cada modelo mudarem na hora. Enter empacota exatamente o que está marcado; `w` salva como padrão do projeto. Marcar uma pasta nunca puxa o que as regras ou o `.gitignore` deixam de fora (`node_modules/`, `.env`); marque esse arquivo diretamente para incluí-lo, e arquivos de segredos continuam mascarados. `cz include` e `cz exclude` sem nada depois também abrem a árvore.

Ou defina o que incluir e excluir numa aba do navegador:

```bash
cz config --ui
```

<p align="center">
  <img src="https://raw.githubusercontent.com/akadeepesh/contextzip/main/assets/config-ui.png" width="820" alt="A interface de configuração: um painel diz que 4,4 MB deste ZIP provavelmente não são código e oferece deixar de fora arquivos grandes, PDFs, arquivos de banco de dados e mais; abaixo, uma árvore de caixas de seleção do projeto com número de arquivos e tamanho por pasta.">
</p>

Uma aba local do navegador onde você marca o que vai no ZIP. Ela mostra o tamanho de cada pasta, aponta o que provavelmente não é código e salva suas escolhas em `.contextzip/config.json`. O servidor escuta só em `127.0.0.1`, exige um token de sessão de uso único e se desliga sozinho quando você termina.

### Empacote no momento em que algo quebra

```bash
cz watch -- npm run dev
```

O contextzip roda o seu comando e observa a saída. Quando aparece um stack trace (erros de Python, Node.js e Java/Kotlin são reconhecidos), aperte `D` para ganhar um ZIP com o erro, um prompt pronto e os arquivos-fonte citados no trace.

## Referência de comandos

| Comando | O que faz |
|---|---|
| `cz` | Detecta o stack, deixa o ruído de fora e empacota o projeto |
| `cz pick` | Escolhe arquivos numa árvore no terminal, com total de tokens ao vivo |
| `cz include PATH…` | Empacota **só** estes caminhos |
| `cz exclude PATTERN…` | Empacota tudo **exceto** estes padrões |
| `cz --git-changes` | Empacota só arquivos modificados, em stage e não rastreados |
| `cz --prompt "task"` | Empacota só os arquivos de que uma tarefa precisa |
| `cz tokens [PATH…]` | Mostra onde estão os tokens e se cabe no Claude, ChatGPT e Gemini |
| `cz github.com/user/repo` | Empacota um repositório do GitHub, GitLab ou Bitbucket sem clonar |
| `cz apply [ZIP]` | Grava no projeto, com segurança, um ZIP devolvido pela IA |
| `cz apply ZIP --pr` | Envia a resposta de uma IA para um repo do GitHub como pull request |
| `cz snapshots` | Lista o que você enviou, para que uma resposta possa ser mesclada |
| `cz init` | Configura um projeto: veja o que seria empacotado e salve os padrões |
| `cz stacks` | Lista as linguagens e frameworks que o contextzip reconhece |
| `cz doctor` | Verifica se tudo funciona nesta máquina |
| `cz completions --install` | Autocompletar com Tab para bash, zsh, fish ou PowerShell |
| `cz watch -- COMMAND` | Roda um comando e empacota contexto de depuração quando aparece um erro |
| `cz config …` | Busca inteligente, local do workspace, a chave opcional do Gemini e a interface visual de configuração |
| `cz mcp` | Roda o servidor MCP para agentes de IA |
| `cz update` | Atualiza para a última release |
| `cz setup-path` | Coloca o `cz` no PATH quando o pip não colocou |

<details>
<summary><b>Opções de execução</b> (funcionam com <code>cz</code>, <code>include</code> e <code>exclude</code>)</summary>

<br>

| Opção | Curta | Descrição |
|---|---|---|
| `--include PATH` | `-i` | Inclui só arquivos sob estes caminhos. Nomear um caminho excluído (como `.env`) o traz de volta. Repetível. |
| `--exclude PATTERN` | `-e` | Padrões extras de exclusão (sintaxe do gitignore). Repetível. |
| `--prompt TEXT` | `-p` | Empacota só os arquivos de que esta tarefa precisa. |
| `--git-changes` | | Inclui só os arquivos que o git aponta como alterados. |
| `--dry-run` | `-n` | Mostra o que seria incluído sem criar o ZIP. |
| `--output FILE` | `-o` | Grava o ZIP exatamente neste caminho. |
| `--no-clipboard` | | Não copia o ZIP para a área de transferência. |
| `--no-gitignore` | | Ignora o `.gitignore` e usa só as regras embutidas. |
| `--verbose` | `-v` | Lista cada arquivo incluído e excluído. |
| `--here` | | Empacota só a pasta em que você está. |
| `--from REPO` | | Empacota um repositório remoto (ou coloque o repo primeiro: `cz github.com/user/repo`). |
| `--ref REF` | | Branch, tag ou commit para `--from`. |
| `--max-tokens N` | | Um orçamento de tokens (`150k`, `1.5m`). Acima dele, nada é gravado. |
| `--trim` | | Com orçamento: deixa de fora arquivos gerados, dados, testes e docs, nessa ordem, até caber. |
| `--for MODEL` | | Mostra se o ZIP cabe neste modelo: `claude`, `chatgpt` ou `gemini`. Repetível. Padrão: todos. |
| `--plain` | | Uma linha por etapa, sem barras nem cores. Também é o que sai quando a saída vai para um pipe. |
| `--json` | | Imprime um objeto JSON em vez da saída de terminal, para editores e scripts. |

</details>

Todo comando aceita `-h`. Para todas as opções de todos os subcomandos, veja **[CLI.md](https://github.com/akadeepesh/contextzip/blob/main/CLI.md)** ou a [referência online](https://www.contextzipcli.com/docs/cli?utm_source=github).

## Configuração

Os dois arquivos de configuração são opcionais. As configurações por projeto ficam em `.contextzip/config.json`; edite na mão ou com `cz config --ui`.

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

O `.contextzip/` é ignorado pelo git por padrão. Para compartilhar essas configurações com o time, faça commit do arquivo explicitamente: `git add -f .contextzip/config.json`. Sua chave de API do Gemini e seus padrões pessoais ficam fora do projeto (`~/.config/contextzip/` ou `%APPDATA%\contextzip\`), então nunca vão para um commit. O guia completo está em [contextzipcli.com/docs/configuration](https://www.contextzipcli.com/docs/configuration?utm_source=github).

### Qual regra vence

Quando discordam, vence a fonte mais específica:

1. **O comando que você digitou.** `exclude` / `--exclude` sempre deixa um arquivo de fora. `include` / `--include` delimita a execução, e um arquivo ou pasta que você nomear é incluído mesmo que seja um `.env`, esteja no `.gitignore` ou seja excluído pela configuração.
2. **A configuração do projeto:** `always_include`, depois `always_exclude`.
3. **O seu `.gitignore`.** Um `!pattern` ali traz de volta um arquivo que as regras embutidas deixariam de fora, como `!.env.example`.
4. **As regras embutidas** do stack detectado.

Incluir uma pasta é delimitar, não sobrescrever: `cz include src/` ainda deixa de fora `src/.env` e o que o `.gitignore` ignora dentro de `src/`. Nomeie o próprio arquivo para incluí-lo. Um arquivo de segredos que acabe no ZIP, por qualquer um desses caminhos, tem os valores mascarados.

<details>
<summary><b>O que é sempre excluído</b></summary>

<br>

Vale para **todo** projeto, qualquer que seja o stack, e também no modo `--git-changes`:

- **Segredos e credenciais:** `.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `*.keystore`, `*.ppk`, chaves privadas SSH (`id_rsa`, `id_ed25519`, …), `.npmrc`, `.netrc`, `.pypirc`, `.pgpass`, configuração de autenticação do Docker, `.aws/credentials`, contas de serviço e arquivos `*credentials*.json`, kubeconfigs
- **Estado de infraestrutura:** `*.tfstate`, `.terraform/`
- **Controle de versão e editores:** `.git/`, `.svn/`, `.hg/`, `.vscode/`, `.idea/`, arquivos de swap, `.DS_Store`
- **Logs, caches e temporários:** `*.log`, `logs/`, `.cache/`, `tmp/`, `*.tmp`, `*.bak`
- **Binários e mídia:** executáveis, bibliotecas compartilhadas, imagens, vídeo, áudio, fontes e arquivos compactados
- **Arquivos padrão do projeto:** `CHANGELOG`, `LICENSE`, `CONTRIBUTING`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, templates de issue/PR do GitHub

Para trazer um de volta, nomeie com `cz include .env`, liste em `always_include`, marque em `cz config --ui` ou tire do ignore no `.gitignore` (`!.env.example`).

</details>

<details>
<summary><b>Onde ficam os arquivos</b></summary>

<br>

O contextzip guarda tudo numa pasta `.contextzip/` na raiz do git (mude com `cz config --set-workspace`):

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

Saídas antigas são limpas automaticamente: `output/` mantém o ZIP mais recente de cada modo e `snapshots/` mantém os 10 mais novos ou os de menos de 14 dias, nunca um que uma resposta no inbox esteja esperando.

</details>

## API Python

O contextzip também é uma biblioteca. As funções se comportam como a CLI, mas retornam objetos Python comuns e lançam exceções em vez de imprimir.

```python
from contextzip import get_files, get_git_changes, create_zip, apply_zip, fetch_remote

collection = get_files(include=["src/"], exclude=["*.log"])   # filtered like the CLI
pkg = create_zip(get_git_changes(), output="/tmp/changes.zip")
print(f"Packed {pkg.file_count} files → {pkg.zip_path}")

repo = fetch_remote("github.com/pallets/click")               # a repository, without cloning it
pkg = create_zip(get_files(repo.project_dir), output=repo.zip_path)
```

Todas as exceções herdam de `ContextzipError`. As assinaturas completas estão na [referência da API](https://www.contextzipcli.com/docs/cli?utm_source=github#python-api).

## Privacidade e segurança

- **Local por padrão.** Empacotar, `apply`, `watch` e a interface de configuração nunca fazem requisições de rede.
- **O uso de rede é opcional.** Só estes recursos usam a rede: `--prompt` se você tiver uma chave do Gemini (envia caminhos, tamanhos, o seu prompt e a stack detectada, nunca o conteúdo dos arquivos), `cz config --smart-search` (baixa um modelo do Hugging Face uma única vez), empacotar um repo remoto (baixa do serviço dele), `apply --pr` (envia os arquivos alterados para o GitHub e abre um pull request) e `cz update` ou `cz doctor --online` (perguntam ao PyPI o número da última versão).
- **Sem telemetria.** Nada é coletado nem enviado.
- **Segredos são excluídos ou mascarados.** Veja [Segredos](#segredos).

Encontrou uma vulnerabilidade? Siga o [SECURITY.md](https://github.com/akadeepesh/contextzip/blob/main/SECURITY.md) e reporte em particular.

## Plataformas suportadas

| | Windows | macOS | Linux |
|---|---|---|---|
| Empacotamento, `apply`, configuração | ✅ | ✅ | ✅ |
| ZIP copiado para a área de transferência como arquivo | ✅ nativo | ✅ via Finder | ✅ X11 (funciona no XWayland), `wl-copy` ou `xclip` |
| `cz watch` | ✅ | ✅ | ✅ |
| Build independente (sem Python) | ✅ x64 | ✅ Apple Silicon e Intel | ✅ x64 e arm64, glibc 2.35+ |

Se não der para usar a área de transferência, o contextzip abre a pasta de saída com o ZIP selecionado e explica o motivo.

## Contribuindo

Contribuições são bem-vindas, principalmente **novas linguagens e frameworks**: uma entrada em `contextzip/stacks.py`, uma lista `PATTERNS` e um caso de teste. O [CONTRIBUTING.md](https://github.com/akadeepesh/contextzip/blob/main/CONTRIBUTING.md) explica o passo a passo. Não quer escrever código? [Peça um recurso](https://www.contextzipcli.com/request-feature?utm_source=github) ou [peça a sua linguagem](https://www.contextzipcli.com/request-language?utm_source=github); os dois viram issues no GitHub ordenadas por 👍.

```bash
git clone https://github.com/akadeepesh/contextzip
cd contextzip
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e . pytest
python -m pytest
```

Se o contextzip te economiza tempo, uma ⭐ ajuda outras pessoas a encontrá-lo.

## Licença

[MIT](https://github.com/akadeepesh/contextzip/blob/main/LICENSE) © Deepesh

<p align="center"><sub>
  Feito por <a href="https://akadeepesh.com?ref=github">Deepesh Kumar</a>. Eu crio ferramentas de automação como esta para equipes: <a href="https://akadeepesh.com?ref=github">fale comigo</a>.
</sub></p>
