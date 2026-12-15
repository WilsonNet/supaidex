# Changelog

All notable changes to AgentDex are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Initial repository: Yomitan v3 build pipeline, validator, and documentation.
- Full Jitendex port completed: 437,367 rows / 211,900 real sequences / 176 banks /
  ~37 MB (`dist/agentdex-full.zip`, revision `2026.12.15.2`), 0 project validation
  errors and 0 Yomitan schema errors. Built with DeepSeek Flash 1214 low reasoning only.
- Full port pipeline (`tools/full_port.py`, `tools/full_repair.py`), salvage + retry
  handling, and `docs/full-port.md`.
- Review handoff for future models: `AGENTS.md`, `docs/review-handbook.md`,
  `tools/qa_report.py`, `tools/review_pack.py`. Both QA tools accept `--full` for the
  full port; `tools/full_edit.py` patches committed full definitions;
  `data/reviews/COVERAGE.md` tracks reviewed sequences; all markdown handoff docs updated
  with full-port counts, commands, rubric, and priorities.
- Seed dictionary generated from 3,000 common Jitendex sequences (3,596
  spelling/reading rows, 7,268 senses), pinned to Jitendex 2026.11.23.0.
- Japanese style guide for learner-friendly monolingual definitions.
- License and attribution notices for Jitendex, JMdict/EDRDG, Tatoeba, JmdictFurigana, and
  the bundled graphics/HanaMinA media.
- Validators: project rules plus Yomitan v3 JSON schemas.
- Generation prompt and batch workflow for LLM or human authoring.
