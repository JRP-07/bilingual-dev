# bilingual-dev

[Español](README.es.md)

An [Agent Skill](https://agentskills.io) for **Claude Code, Cursor, GitHub Copilot, OpenAI Codex and Gemini CLI** that helps developers who work between English and Spanish write the right language in the right place, without mixing them badly.

## What it does

- **Commits and pull requests.** Reads the repository's history and writes Conventional Commits and PR descriptions in the language the project already uses, with proper accents in Spanish.
- **Bilingual docs.** Creates `README.md` + `README.es.md` (or `docs/en/` + `docs/es/`), adds the language switch, and keeps both versions in sync: when one changes, it carries the same change to the other instead of retranslating everything.
- **App text (i18n).** Translates locale files (JSON, ARB, YAML, `.po`), keeping keys, placeholders and plural rules intact, with neutral, consistent Spanish.

It ships a glossary of developer terms and two checkers that also work on their own.

## Install

**Claude Code**, as a plugin:

```
/plugin marketplace add JRP-07/bilingual-dev
/plugin install bilingual-dev@bilingual-dev
```

**Any supported tool**, with the installer:

```bash
git clone https://github.com/JRP-07/bilingual-dev.git
cd bilingual-dev
./install.sh cursor copilot
```

| Tool | `./install.sh` name | Installed for your user in | With `--project DIR` |
|---|---|---|---|
| Claude Code | `claude` | `~/.claude/skills/` | `.claude/skills/` |
| Cursor | `cursor` | `~/.cursor/skills/` | `.cursor/skills/` |
| GitHub Copilot (VS Code, CLI) | `copilot` | `~/.copilot/skills/` | `.github/skills/` |
| OpenAI Codex | `codex` | `~/.agents/skills/` | `.agents/skills/` |
| Gemini CLI | `gemini` | `~/.gemini/skills/` | `.gemini/skills/` |

Use `./install.sh all` for every tool. Run it again after `git pull` to update.

## Usage

**Requirements:** `git` and Python 3 (plus PyYAML for YAML locale files: `pip install pyyaml`).

Open your AI tool in your project and ask in your own words. For example:

- *"Write the commit message for what I have staged"*: it checks the language of your recent commits and follows it.
- *"Add a Spanish version of the README"* or *"I changed the README, update the Spanish one"*: it creates `README.es.md` with the language links, or carries over only what changed.
- *"Translate the new strings in locales/en.json to Spanish"*: it fills `es.json` without touching keys or placeholders and runs the checker.

The skill starts on its own when the request matches. To call it explicitly: `/bilingual-dev` in Claude Code (`/bilingual-dev:bilingual-dev` if you installed the plugin), or mention "bilingual-dev" in Cursor, Copilot, Codex or Gemini CLI. It never commits or pushes unless you ask.

**Uninstall:** `/plugin uninstall bilingual-dev@bilingual-dev` in Claude Code, or delete the `bilingual-dev` folder from the tool's skills folder in the table above.

## The checkers on their own

Both need only Python 3 (and PyYAML for YAML files).

**Docs in sync**: finds language pairs and reports which version is older and where headings, code blocks, tables, images or links differ.

```bash
python3 skills/bilingual-dev/scripts/docs_sync.py path/to/repo
```

```
== README.md [main]  ↔  README.es.md [es]
  README.md: last change e0063b6 2026-12-24
  README.es.md: last change e0063b6 2026-12-24
  ! code blocks differ: README.md has 4, README.es.md has 3
```

**Translations complete**: compares locale files and reports missing, empty, stale and untranslated keys and placeholder mismatches.

```bash
python3 skills/bilingual-dev/scripts/i18n_check.py --allowlist locales/i18n_allowlist.json locales/en.json locales/es.json
python3 skills/bilingual-dev/scripts/i18n_check.py locale/es/LC_MESSAGES/messages.po
```

The optional JSON allowlist maps message keys to short review reasons. It suppresses identical-value warnings only for listed keys; unlisted identical strings still surface. Placeholder mismatches always remain errors, including for allowlisted keys.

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

Both exit with code `1` when there is something to fix, so they can run in CI.

## Contributing

Glossary entries, new locale formats and support for more language pairs are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
