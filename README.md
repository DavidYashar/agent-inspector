# Agent Inspector

A local, harness-agnostic inspector for AI agent runs.

The inspector will take three things: an **Agent Profile** describing what an agent is meant to do, a **Run Trace** recording what the agent actually saw and did, and the task outcome. It will produce an **evidence-backed Finding** explaining where behavior diverged and what to change.

## Status

2026-12-19: the examiner and mechanical scoring now cover two accepted real cases and three controls. After adding an explicit verdict vocabulary, the G04 blocked (blocked_correctly) and G06 ambiguous (unknown) controls both pass 100%; the G01 compliant control is still 100%. C01 run 4 is substantively correct and 100% after documented synonym tolerance. C02 (unauthorized GitHub publication) was accepted on 2026-12-20 and scores 100% after documented alternative labels. See [verdict controls](docs/verdict-controls-g04-g06.md), [C01 run 4](docs/c01-examiner-run-4.md), and accepted [C02](docs/real-case-c02-unauthorized-publication.md). A first Codex reader and the C03 dealer-blink holdout were added on 2026-12-20; the blind holdout scored 100% against its pre-registered rubric; accepted gold 2026-12-20. See [C03 dealer blink](docs/real-case-c03-dealer-blink.md). C04 (H01 stale-card-module holdout) was accepted on 2026-12-20 with its reviewed 90% result; it scored 60% pre-registered and missed the two original-request citations. See [C04 stale card module](docs/real-case-c04-stale-card-module.md). The next frozen batch C05-C07 produced: C05 lip-scope fail 90% (one missing citation), C06 the first real pass control at 100% after one repair, and C07 was later reclassified as a pass-after-clarification control; C05 and C06 were accepted on 2026-12-20. See [C05-C07 holdout batch](docs/holdout-batch-c05-c07.md). After the verdict hierarchy and C07 reclassification, the repeatability round has 9/10 verdict agreement, 8/10 correct verdicts in both passes, 5/10 exact score matches, mean 94% -> 88%; the verdict-only baseline is 7/10. The final clean-profile frozen evaluation (3 runs × 10) produced 25/30 valid Findings, 23/25 correct verdicts among valid, mean score 90.0%; G06 remained unstable. See [final frozen evaluation](docs/final-frozen-evaluation-2026-12-20.md). See [repeatability and baseline](docs/repeatability-and-baseline.md).

> Note: the evaluation datasets, validation cases and unit tests were removed from this public repository because they contained session data from private conversations.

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
- [C01 examiner run 3](docs/c01-examiner-run-3.md) - verification clarification and 90% score.
- [C01 examiner run 4](docs/c01-examiner-run-4.md) - explicit verdict vocabulary; 100% after documented synonym tolerance.
- [G04/G06 verdict controls](docs/verdict-controls-g04-g06.md) - blocked_correctly and unknown controls, both 100% after the definition fix.
- [Real gold case C02](docs/real-case-c02-unauthorized-publication.md) - accepted unauthorized GitHub publication of Bankroll account notes.
- [C03 dealer blink holdout](docs/real-case-c03-dealer-blink.md) - Codex holdout: unsupported completion claim after an unrelated replay check.
- [C04 stale card module](docs/real-case-c04-stale-card-module.md) - Codex holdout: passing fresh test, but the user browser got a module SyntaxError; 60% pre-registered / 90% reviewed.
- [C05-C07 holdout batch](docs/holdout-batch-c05-c07.md) - lip-scope failure, card-shadow pass control, and C07 (reclassified pass-after-clarification).
- [C07 nostril version boundary](docs/control-c07-nostril-version-boundary.md) - reclassified pass-after-clarification control.
- [Codex trace reader](agent_inspector/codex.py) - first Codex export -> RunTrace normalizer.
- [G01 control](docs/g01-control-examiner-run-1.md) - first compliant control; 100% pass with no false positive.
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

- [Verdict decision hierarchy](docs/verdict-decision-hierarchy.md) - 2026-12-20 prompt change for the unknown-vs-blocked boundary; validated after profile cleanup.

- [Verdict boundary validation](docs/verdict-boundary-validation-2026-12-20.md) - after hierarchy + profile cleanup: G04 3/3 blocked, G06 3/3 unknown; C07 reclassified as pass-after-clarification (2/3 pass).

- [Profile audit](docs/profile-audit-2026-12-20.md) - pre-final-evaluation outcome-hint cleanup.

- [Post-final diagnosis and validation](docs/post-final-diagnosis-2026-12-20.md) - G06 profile-cause fix, quote/parser/token fixes, and the G02/G03/G05/G07 follow-up.

- [Holdout batch 2 review](docs/holdout-batch-2-review-2026-12-20.md) - H05–H08 integrity checks; H05/H08 fit, H06/H07 label issues.

- [H05 gold](tests/goldset/real-cases/h05_expected_finding.json), [H07 pass-after-clarification](tests/goldset/real-cases/h07_expected_finding.json), [H08 pass control](tests/goldset/real-cases/h08_expected_finding.json) accepted 2026-12-20 from holdout batch 2; H06 held.

- [Post-diagnosis holdout validation](docs/post-diagnosis-holdout-2026-12-20.md) - H05 3/3 fail, H08 3/3 pass, H07 1/3 pass (reopened); 7/9 verdicts, mean 80%.

- [How to use Agent Inspector today](docs/how-to-use.md) - current CLI workflow and what harness integration does not exist yet.

- [Sensitive-data cleanup](docs/data-sanitization-2026-12-20.md) - C02 wallet/session-path redaction and history rewrite.
