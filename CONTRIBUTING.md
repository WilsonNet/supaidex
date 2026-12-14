# Contributing

## Ground rules

1. Read [`STYLE_GUIDE.md`](STYLE_GUIDE.md). Definitions that break it are rejected even if
   they are otherwise correct.
2. Never copy text from another dictionary. Write original wording.
3. Keep Jitendex structure: one output sense per source sense, same order, same tags, same
   rules, same sequence.
4. Run `python -m agentdex.validate dist/agentdex.zip` and `pytest` before opening a PR.
5. Keep the data license CC BY-SA 4.0 and the code license MIT.

## Fixing a definition

Small fixes go directly into `data/generated/<batch>.json`:

```json
{"term": "歩く", "senses": [{"defs": ["..."], "...": "..."}]}
```

Then rebuild:

```bash
python -m agentdex.merge
python -m agentdex.build
python -m agentdex.validate dist/agentdex.zip
```

Do not edit `dist/agentdex.zip` by hand; it is generated.

## Adding words

The seed selection is controlled by `data/selection.json`. To add a word that Jitendex has,
mark it as selected and create a batch; to add a word Jitendex does not have, open an issue
first. AgentDex is a Jitendex port, not a separate dictionary project.

## Reviewing AI output

Reviewers should check, in this order:

1. circular definition (headword inside definition),
2. missing or merged senses,
3. unnatural Japanese or machine-translation tone,
4. wrong register (archaic/formal/casual),
5. examples that do not actually use the headword with the defined sense,
6. leftover English,
7. copied phrasing from another dictionary.

Record systematic findings in `docs/qa.md` so the prompts and validators improve.

## Commit style

Conventional Commits, small and scoped:

```
feat(data): add 120 common verbs
fix(data): remove circular definition for 歩く
feat(tools): validate example keyword usage
docs: explain licensing obligations
```

## Licensing of contributions

By contributing, you agree that dictionary content is licensed CC BY-SA 4.0 and code is
licensed MIT. Do not contribute text you cannot license that way.
