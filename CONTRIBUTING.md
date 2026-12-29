# Contributing

Issues and pull requests are welcome in English or Spanish.

**Contributions in other languages are also welcome, although they may take longer to be reviewed.**

## Good places to start

- **Glossary.** Add or correct terms in `skills/bilingual-dev/references/glossary.md`. Say in the pull request which countries you checked the term with.
- **Locale formats.** Add a loader to `skills/bilingual-dev/scripts/i18n_check.py` (Android `strings.xml`, iOS `.strings`, `.xliff`).
- **Placeholder styles** your framework uses that the checker misses.
- **More language pairs.** The checkers are language-agnostic; the skill and glossary focus on English and Spanish today.

## Testing a change

1. Run the checker you changed on a small pair of files with a known mistake, and on a correct pair.
2. Check that the mistake is reported and the exit code is `1`, and that the correct pair exits with `0`.
3. If you changed the docs, run `python3 skills/bilingual-dev/scripts/docs_sync.py .` on this repository: both READMEs must stay in sync.

## Testing the skill

Run `./install.sh --project <a test project> claude` (or `cursor`, `copilot`…), open that tool in the test project and ask it for a commit message, a Spanish README or a translation.
