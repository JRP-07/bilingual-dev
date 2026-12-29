---
name: bilingual-dev
description: Work in English and Spanish in a codebase without mixing them badly. Writes commit messages and pull request descriptions in the language the repository already uses (Conventional Commits), creates and keeps bilingual documentation in sync (README.md and README.es.md, docs in both languages), and translates and checks app text in i18n files (JSON, ARB, YAML, .po) with placeholders, plurals and consistent terminology. Use this skill whenever the user asks for a commit message or PR description, wants a README or docs in Spanish or English or both, says one language version of the docs is out of date, asks to translate or add a language to an app, works with locale files such as en.json, es.json, messages.po or app_es.arb, or writes to you in Spanish about code, docs or UI text, even if they never say "bilingual".
---

# bilingual-dev

Help developers who work between Spanish and English produce text that reads as if a careful native speaker wrote it, in the right language for each place: commits, pull requests, documentation and the app's own interface.

Talk to the user in the language they write in. The language of what you write into the repository is a separate decision, made per artifact as described below; never switch it just because the user wrote to you in Spanish.

## Decide the language of each artifact

| Artifact | How to decide |
|---|---|
| Commit messages | Look at the last 20 subjects (`git log -20 --format=%s`). Count each of the newest 3 subjects twice and each older subject once. If the top language scores differ by 2 or less, ask the user which language to use. Also ask if any of the newest 5 clearly uses another language than the top-scoring one. For a new or empty repo, use English for public or open source projects; otherwise ask once. |
| Pull request descriptions | Same language as the commits, unless the repository's PR template or recent PRs (`gh pr list --state all --limit 10`) use another. |
| Code identifiers and code comments | Keep what the codebase uses. Do not translate existing identifiers. |
| Documentation | English as the main version for public projects (reach), plus a Spanish version when the user wants it; the user may choose Spanish as main. Keep both in sync (below). |
| App interface text | Every locale the app supports, with the source locale as reference. |

Never mix languages inside one commit subject, one sentence or one UI string. Technical terms that developers say in English in both languages (commit, branch, merge, pull request, framework) are not mixing; see `references/glossary.md`.

## Commits and pull requests

Use [Conventional Commits](https://www.conventionalcommits.org) unless the repository clearly uses another convention.

```
<type>(<optional scope>): <subject>

<body: what changed and why, wrapped at 72 characters>

<footer: BREAKING CHANGE: ..., Closes #12>
```

- Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `build`, `ci`, `style`. Types and scopes stay in English in both languages; they are keywords tools parse.
- Subject in the imperative and without a final period. English: `fix(auth): handle expired tokens`. Spanish: infinitive or imperative, kept consistent with the repo (`fix(auth): manejar tokens expirados` or `fix(auth): maneja tokens expirados`); if the repo has no Spanish history, use the infinitive.
- Subject of 50 characters or less where possible, 72 at most. Spanish runs longer: cut words, not meaning.
- Spanish keeps its accents and ñ in commits (`añadir validación`), never `anadir validacion`.
- Read the staged diff (`git diff --staged`) before writing; describe what the change does, not the files touched. One logical change per commit: if the diff mixes unrelated changes, propose one message per commit with the `git restore --staged` / `git add` commands to split it, and also give a single combined message in case they prefer one commit.
- Files you edited yourself in the same request (a translation, a docs update) are not staged: say which commit they belong to and include them in the staging commands.
- A PR description has: a one-line summary, what changed (short bullets), why, how to test, and linked issues. Follow the repository's PR template when there is one.
- Write the message for the user to review. Commit, push or open the PR only when they ask.

## Bilingual documentation

**Layout.** Pair files by name, so readers and tools find them: `README.md` with `README.es.md`; for a docs folder, either `docs/guide.md` with `docs/guide.es.md`, or `docs/en/` with `docs/es/`. Follow what the repo already does. Put a language switch on the first lines of each version: `[Español](README.es.md)` in the English file and `[English](README.md)` in the Spanish one.

**Check sync** with the bundled script whenever docs change or the user asks whether they are up to date:

```bash
python3 <skill-dir>/scripts/docs_sync.py <repo-path>
```

It finds language pairs and reports, per pair, the last commit that touched each file and any difference in headings, code blocks, links, images and tables. A version whose last change is older, or whose structure differs, needs updating.

**Updating.** Find what changed in the newer version (`git log -p --follow <file>` since the older one's last commit, or `git diff <old-commit> HEAD -- <file>`), and apply the same change to the other version. Translate the change, not the whole file again: a full retranslation throws away edits people made by hand.

**Translating docs.**

- Leave untouched: code blocks, commands, file paths, identifiers, API names, URLs, version numbers, environment variable names and output samples.
- Translate: prose, headings, table text, image alt text and link text (keep the URL; point to the other language's file when both exist).
- Write neutral Spanish that works across Latin America and Spain: `tú` for the reader in docs, no regional slang, `computadora`/`ordenador` avoided in favour of `equipo` when possible. See `references/glossary.md` for terms and typography (¿ ¡, accents, sentence-case headings, number formatting).
- Keep the same structure, so the sync check stays meaningful: same headings in the same order, same code blocks.

## App interface text (i18n)

**Find the setup first.** Locate the locale files and the library (`i18next`, `react-intl`, `vue-i18n`, Flutter ARB, Rails YAML, gettext `.po`, Android `strings.xml`, iOS `.strings`). Follow its conventions for keys, plurals and interpolation.

**Check before and after translating** with the bundled script:

```bash
python3 <skill-dir>/scripts/i18n_check.py [--allowlist FILE] <source-file> <target-file> [more targets…]
```

It supports JSON, ARB, YAML (if PyYAML is installed) and `.po`, and reports keys missing in the target, keys that no longer exist in the source, values left empty or identical to the source, and placeholder mismatches (`{name}`, `{{count}}`, `%{name}`, `%s`, `%d`, `%1$s`, `%(name)s`, `{0}`, ICU `{count, plural, …}`). Exit code 1 means something to fix.

An optional JSON allowlist maps reviewed message keys to short reasons. It suppresses identical-value warnings for listed keys only. Unlisted identical strings still warn, and placeholder mismatches always remain errors, including for allowlisted keys.

**Translating strings.**

- Never translate keys, placeholders, HTML or markdown tags, or ICU syntax keywords (`plural`, `select`, `one`, `other`). Translate only the human text inside them.
- Plurals: use the library's plural forms. Spanish needs `one` and `other` (and `many` in some CLDR versions for large numbers); never build plurals by concatenation. Without plural support, word the string so the number needs no agreement (`Productos: {count}`), and if the source string already has the problem (`{count} items` shows "1 items"), point it out and suggest a plural key.
- Gender: prefer neutral wording (`Te damos la bienvenida` instead of `Bienvenido`) over `o/a`, `@` or `x`.
- Pick `tú` or `usted` once per app (most consumer apps use `tú`) and keep it in every string.
- Spanish text is often 20–30 % longer than English: flag strings that sit in buttons, tabs or narrow layouts, and offer a shorter variant.
- Consistency: the same English term gets the same Spanish term everywhere in the app. Before translating many strings, scan the existing target file for the terms it already uses and follow them.
- Dates, numbers and currency come from the locale (`Intl`, `NumberFormat`, the framework's formatter), not from hard-coded strings in the translation.
- Strings that are still hard-coded in the code are part of the job: list them and offer to move them to the locale files.

## Final report

Say what you wrote or changed, per artifact and language, and what you left for the user to decide (the commit message to approve, terms you chose, strings flagged as too long). Keep it short.
