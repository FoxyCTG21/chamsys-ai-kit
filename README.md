# chamsys-ai-kit

Kit **no oficial** para que cualquier IA conozca y use bien los productos de [ChamSys](https://www.chamsys.co.uk) (MagicQ, QuickQ, MediaMaster, GeNetix, MagicVis, MagicHD, 10Scene, TouchScene, SnakeSys) a partir de su [documentación oficial](https://docs.chamsys.co.uk/chamsys-docs/index.html).

*Unofficial kit that gives any AI grounded knowledge of ChamSys products, built from the official docs. English summary at the bottom.*

## Qué incluye

| Pieza | Para qué sirve |
|---|---|
| `chamsys_kb/` | Descarga la documentación (rastreo educado), la convierte a Markdown y crea un **índice de búsqueda local** (SQLite FTS5, sin dependencias de nube ni embeddings). CLI + **servidor MCP**. |
| `skills/` | Skills de Claude: `chamsys-docs` (consultar antes de responder) y `chamsys-troubleshoot` (diagnóstico). |
| `agents/` | Subagentes de Claude Code: `chamsys-expert`, `magicq-programmer`, `chamsys-network-integration`, `chamsys-release-notes`. |
| `prompts/system-prompt.md` | Prompt universal para ChatGPT (GPT personalizado), Gemini (Gem), Claude Projects, modelos locales... |
| `AGENTS.md` | Instrucciones para Codex, Cursor, Copilot, Gemini CLI y similares. |
| `llms.txt`, `catalog/pages.tsv` | Catálogo de páginas (producto, versión, título, URL oficial) para IA con acceso web. |
| `mcp/mcp.example.json` | Configuración MCP de ejemplo (Claude Desktop, Cursor, etc.). |

## Aviso sobre derechos (importante)

La documentación es © ChamSys Ltd y su `robots.txt` indica `search=yes, ai-train=no, use=reference`. Por eso **este repositorio no contiene los manuales**: cada usuario los descarga en su equipo a la carpeta `data/` (ignorada por git) y los usa solo para consulta, citando siempre la URL oficial. **No los uses para entrenar modelos.** Detalles en [NOTICE.md](NOTICE.md).

## Instalación

Requiere Python 3.10+.

```powershell
git clone https://github.com/FoxyCTG21/chamsys-ai-kit
cd chamsys-ai-kit
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m chamsys_kb sync     # ~600 páginas, unos 15-30 min la primera vez
```

(Linux/macOS: `.venv/bin/...`.) `sync` es reanudable: lo ya descargado no se vuelve a pedir; `--refresh` fuerza actualizar, `--component magicq` limita a un producto.

## Uso

**Línea de comandos**

```powershell
.venv\Scripts\python -m chamsys_kb search "cue stack tracking" -c magicq
.venv\Scripts\python -m chamsys_kb get magicq/1.9.9.x/manual/busking
.venv\Scripts\python -m chamsys_kb list
```

Las búsquedas se hacen en inglés (la doc está en inglés); la IA responde en tu idioma.

**Claude Code / Claude Desktop (MCP + skills + agentes)**

```powershell
powershell -File scripts/install.ps1                      # copia skills y agentes a ~/.claude
claude mcp add chamsys-docs -- "<repo>\.venv\Scripts\python.exe" -m chamsys_kb serve
```

Herramientas MCP: `chamsys_search`, `chamsys_get_page`, `chamsys_list_products`. Para otros clientes MCP usa `mcp/mcp.example.json`.

**Otras IA sin MCP** (ChatGPT, Gemini, etc.): pega `prompts/system-prompt.md` como instrucciones y dale acceso a `docs.chamsys.co.uk` o a `llms.txt`.

**Prueba rápida de calidad**

```powershell
.venv\Scripts\python tests/typical_queries.py   # 18 consultas típicas; debe dar 18/18
.venv\Scripts\python tests/carousel.py          # carrusel: 76 preguntas (ES/EN) en rondas de 10, por categoría
.venv\Scripts\python tests/carousel.py -q --top 3   # solo fallos + resumen, criterio estricto (top 3)
```

El banco de preguntas está en `tests/questions.json` (añade las tuyas: `q`, `cat`, `expect` = fragmentos esperados en la URL). El buscador entiende español básico (glosario ES→EN en `chamsys_kb/query.py`), infiere el producto si lo nombras ("QuickQ ...", "GeNetix ...") y reconoce preguntas de novedades/versiones ("novedades de la 1.9.7").

**Registro MCP desde cualquier carpeta** (el servidor necesita encontrar el paquete y los datos):

```powershell
claude mcp add chamsys-docs -s user -e "CHAMSYS_KB_DATA=<repo>\data" -e "PYTHONPATH=<repo>" -- "<repo>\.venv\Scripts\python.exe" -m chamsys_kb serve
```

## Cómo está hecho

`sitemap.xml` -> páginas Antora (`article.doc`) -> Markdown con enlaces absolutos -> troceado por encabezados -> FTS5 con ranking BM25 (título x6, encabezado x4, texto x1) y stemming. Si una sección existe en varias versiones, se muestra la más reciente salvo que pidas `-v`.

## Contribuir

Mejoras de agentes/skills/prompts bienvenidas. No subas `data/` ni copias de los manuales.

## English summary

Local, cloud-free search index + MCP server + Claude skills/agents + universal prompts for the official ChamSys docs. The docs are not redistributed (site policy: `ai-train=no`); you download them locally with `python -m chamsys_kb sync`, then query via CLI or MCP and always cite the official URL. Unofficial project; MIT for code, ChamSys docs remain (c) ChamSys Ltd.
