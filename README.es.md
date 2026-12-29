# bilingual-dev

[English](README.md)

Una [Agent Skill](https://agentskills.io) para **Claude Code, Cursor, GitHub Copilot, OpenAI Codex y Gemini CLI** que ayuda a quienes programan entre inglés y español a escribir en el idioma correcto en cada lugar, sin mezclarlos mal.

## Qué hace

- **Commits y pull requests.** Lee el historial del repositorio y escribe commits con Conventional Commits y descripciones de PR en el idioma que ya usa el proyecto, con tildes correctas en español.
- **Documentación bilingüe.** Crea `README.md` + `README.es.md` (o `docs/en/` + `docs/es/`), añade el enlace para cambiar de idioma y mantiene ambas versiones sincronizadas: cuando una cambia, lleva el mismo cambio a la otra en vez de traducir todo de nuevo.
- **Textos de la app (i18n).** Traduce archivos de idiomas (JSON, ARB, YAML, `.po`) sin tocar claves, variables ni reglas de plural, con un español neutro y consistente.

Incluye un glosario de términos de desarrollo y dos verificadores que también funcionan por separado.

## Instalación

**Claude Code**, como plugin:

```
/plugin marketplace add JRP-07/bilingual-dev
/plugin install bilingual-dev@bilingual-dev
```

**Cualquier herramienta compatible**, con el instalador:

```bash
git clone https://github.com/JRP-07/bilingual-dev.git
cd bilingual-dev
./install.sh cursor copilot
```

| Herramienta | Nombre en `./install.sh` | Se instala para tu usuario en | Con `--project CARPETA` |
|---|---|---|---|
| Claude Code | `claude` | `~/.claude/skills/` | `.claude/skills/` |
| Cursor | `cursor` | `~/.cursor/skills/` | `.cursor/skills/` |
| GitHub Copilot (VS Code, CLI) | `copilot` | `~/.copilot/skills/` | `.github/skills/` |
| OpenAI Codex | `codex` | `~/.agents/skills/` | `.agents/skills/` |
| Gemini CLI | `gemini` | `~/.gemini/skills/` | `.gemini/skills/` |

Usa `./install.sh all` para todas. Para actualizar, haz `git pull` y vuelve a ejecutarlo.

## Uso

**Requisitos:** `git` y Python 3 (y PyYAML para archivos de idiomas en YAML: `pip install pyyaml`).

Abre tu herramienta de IA en tu proyecto y pídelo con tus palabras. Por ejemplo:

- *"Escribe el mensaje de commit de lo que tengo en stage"*: revisa el idioma de tus últimos commits y lo sigue.
- *"Agrega una versión en español del README"* o *"Cambié el README, actualiza el de español"*: crea `README.es.md` con los enlaces de idioma, o lleva solo lo que cambió.
- *"Traduce al español los textos nuevos de locales/en.json"*: completa `es.json` sin tocar claves ni variables y ejecuta el verificador.

La skill se activa sola cuando la petición encaja. Para llamarla a propósito: `/bilingual-dev` en Claude Code (`/bilingual-dev:bilingual-dev` si la instalaste como plugin), o menciona "bilingual-dev" en Cursor, Copilot, Codex o Gemini CLI. Nunca hace commit ni push si no se lo pides.

**Desinstalar:** `/plugin uninstall bilingual-dev@bilingual-dev` en Claude Code, o borra la carpeta `bilingual-dev` de la carpeta de skills de tu herramienta (ver la tabla de arriba).

## Los verificadores por separado

Solo necesitan Python 3 (y PyYAML para archivos YAML).

**Documentación sincronizada**: encuentra los pares de idiomas e indica qué versión está atrasada y dónde difieren títulos, bloques de código, tablas, imágenes o enlaces.

```bash
python3 skills/bilingual-dev/scripts/docs_sync.py ruta/al/repo
```

```
== README.md [main]  ↔  README.es.md [es]
  README.md: last change e0063b6 2026-12-24
  README.es.md: last change e0063b6 2026-12-24
  ! code blocks differ: README.md has 4, README.es.md has 3
```

**Traducciones completas**: compara archivos de idiomas e indica claves que faltan, vacías, obsoletas o sin traducir, y variables que no coinciden.

```bash
python3 skills/bilingual-dev/scripts/i18n_check.py --allowlist locales/i18n_allowlist.json locales/en.json locales/es.json
python3 skills/bilingual-dev/scripts/i18n_check.py locale/es/LC_MESSAGES/messages.po
```

La lista JSON es opcional y asigna una razón breve a cada clave revisada. Suprime avisos de valores idénticos solo para las claves incluidas; las nuevas claves siguen apareciendo. Los errores de variables siempre permanecen activos, incluso para claves incluidas en la lista.

```json
{
  "app.name": "Brand name, kept in English",
  "errors.not_found": "Reviewed: English is the intended UI text here"
}
```

```
Placeholder mismatches (1)
  greeting: missing {name}; unexpected {nombre}
```

Ambos terminan con código `1` cuando hay algo que corregir, así que sirven en CI.

## Contribuir

Se agradecen entradas para el glosario, nuevos formatos de archivos de idiomas y soporte para más pares de idiomas. Mira [CONTRIBUTING.md](CONTRIBUTING.md).

## Licencia

[MIT](LICENSE)
