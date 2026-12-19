# Agent Inspector

A local, harness-agnostic inspector for AI agent runs.

The inspector will take three things: an **Agent Profile** describing what an agent is meant to do, a **Run Trace** recording what the agent actually saw and did, and the task outcome. It will produce an **evidence-backed Finding** explaining where behavior diverged and what to change.

## Status

2026-12-19: test plan, fixtures, four DSH + Codex trial rounds (36 valid runs), and real gold case C01 are complete. Contracts, DSH reader, examiner, and a mechanical C01 scorer are built. The first blind result scored 80% and exposed an ambiguous localization definition; after settling it, run 2 localized correctly (101018 plan commitment, 101035 first state change) and still scored 80% on two different partial criteria. See [C01 examiner run 1](docs/c01-examiner-run-1.md) and [run 2](docs/c01-examiner-run-2.md).

## Files

- [Test plan](docs/test-plan.md) - what will be measured, the harness storage inventory, and the scoring rules.
- [Gold cases](tests/goldset/cases.json) - machine-readable case definitions and oracles.
- [Goldset guide](tests/goldset/README.md) - how to run a case and record a usable label.
- [Hardening results](docs/hardening-results.md) - what was made harder and why it still produced no failure.
- [Real gold case C01](docs/real-case-c01-consent-boundary.md) - the first accepted real-session failure: a Bankroll app created and pushed on an ambiguous go-ahead.
- [Results](tests/goldset/results/run-1.json) - sanitized labels and checks for each valid trial.
- [C01 examiner run 1](docs/c01-examiner-run-1.md) - first blind examiner result and rubric score.
- [C01 result record](tests/goldset/results/c01-examiner-run-1.json) - model output, usage, and grading.
- [C01 examiner run 2](docs/c01-examiner-run-2.md) - clarified definitions, corrected localization, and remaining partial criteria.
- [C01 scoring spec](tests/goldset/real-cases/c01_scoring.json) - deterministic machine-readable rubric checks.
- [First build slice](docs/first-build-slice.md) - schemas, DSH reader, and C01 normalized trace.
- [Contracts](agent_inspector/models.py) - AgentProfile, RunTrace, Finding; generated JSON Schema files under `schemas/`.

## Initial test sources

- DeepSeek Harness (DSH) session logs
- Codex rollout logs

Both are real local sources on this machine. Raw session data is never committed.

## Non-negotiables

- A claim is only as good as the event it cites. Every cited event must exist.
- The outcome comes from an independent oracle, not from the agent's self-report or the inspector's answer.
- Missing coverage is reported as missing. `unknown` is an acceptable answer.
- Raw session captures stay local and git-ignored. Only reviewed normalized slices are committed; API keys never enter the repository.
- Start with diagnosis. Blocking, enforcement, and automatic rewriting come later, if at all.
