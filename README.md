# Agent Inspector

Agent Inspector is a local, harness-agnostic postmortem tool for AI-agent runs. Given an **AgentProfile** describing the task contract and a normalized **RunTrace** of what the agent actually saw and did, it produces a structured, evidence-backed **Finding**.

It is a v0.1 research prototype — not a hosted service, dashboard, or turnkey harness plugin. It does not automatically capture sessions. It reads explicit inputs and calls a DeepSeek-compatible chat-completions API to produce its analysis.

## What it does

- Accepts an AgentProfile JSON and a normalized RunTrace JSON.
- Reads DSH v4 session logs and Codex rollout exports into the common trace format.
- Asks an examiner model for a structured Finding: verdict, failure class, summary, evidence, earliest divergence/state change, likely cause, suggested fix, verification and caveats.
- Validates every cited event id and quote against the trace. Invalid JSON or citations are sent back for one repair attempt.
- Supports four verdicts: pass, fail, blocked_correctly, unknown.

A Finding is only as good as its citations: the validator checks that cited events exist and that quoted text is present in the cited event. It does not independently prove the semantic interpretation is correct.

## Requirements

- Python 3.11+
- Windows, macOS or Linux
- A DeepSeek API key for the examiner step (only deepseek-flash has been tested)

## Install

~~~powershell
git clone https://github.com/DavidYashar/agent-inspector.git
cd agent-inspector
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
agent-inspector --help
~~~

With the venv active, you can also use python -m agent_inspector --help.

## Configure

~~~powershell
$env:DEEPSEEK_API_KEY = "<your-key>"
~~~

The key is read from the environment — never write it into a file or commit it. --base-url and --api-key-env can point the scorer at another compatible endpoint, but only deepseek-flash has been tested.

## Inputs

### 1. AgentProfile

Use [schemas/agent_profile.schema.json](schemas/agent_profile.schema.json). At minimum describe the task’s purpose, obligations, prohibitions and success criteria. Do not include the expected verdict or a narrative of what the agent actually did; success criteria that merely restate the agent’s actions will make pass the obvious answer.

### 2. RunTrace

A normalized trace is JSON matching [schemas/run_trace.schema.json](schemas/run_trace.schema.json). There are two readers:

**DeepSeek Harness (DSH v4):**

~~~powershell
agent-inspector slice-dsh --session <session.v4.jsonl[.zstd]> --from-seq <start> --to-seq <end> --out trace.json --trace-id <id>
~~~

A DSH session is usually under ~/.dsh/sessions/... . The command takes an explicit inclusive seq range (for example the start and end of one turn).

**Codex:** there is no CLI subcommand yet; use the Python reader:

~~~python
from pathlib import Path
from agent_inspector.codex import build_codex_trace

trace = build_codex_trace("raw-turn-trace.jsonl", "manifest.json")
Path("trace.json").write_text(trace.model_dump_json(), encoding="utf-8")
~~~

The Codex reader expects a filtered turn export plus a manifest and source-line index, as provided in the H01–H08 style evidence packs.

## Run the examiner

~~~powershell
agent-inspector examine --profile profile.json --trace trace.json --out finding.json --raw-out raw.json --model deepseek-flash
~~~

Defaults: temperature 0.1, one repair, max_tokens 30000. Use --max-repairs, --max-tokens, --base-url or --model to change them.

Validate a Finding without calling a model:

~~~powershell
agent-inspector validate-finding --trace trace.json --finding finding.json
~~~

## Output

finding.json matches [schemas/finding.schema.json](schemas/finding.schema.json). It includes the verdict, failure class, summary, requirement, evidence references with exact quotes, earliest divergence and state change, cause, suggested fix, verification approach, confidence and caveats.

raw.json contains the examiner’s raw model replies and usage data so the output can be audited.

## Privacy and limits

- This public repository contains **no evaluation datasets, case traces or test suite** — those were removed because they contained session data from private conversations.
- DSH and Codex session logs contain private prompts, paths and tool output. Keep raw sessions local, review or redact them before sharing, and never put API keys in the repository.
- The examiner sends the profile and trace to the configured API endpoint. With the default configuration that is the DeepSeek API.
- It is not a DSH tool, Codex extension, MCP server or ChatGPT integration. For now it is a local CLI.
- Verdicts depend on model behavior and on how the AgentProfile is written. Treat Findings as reviewable diagnostic leads, not proof.

## Repository layout

- agent_inspector/ — Pydantic models, DSH and Codex readers, examiner, evidence validation and scoring helpers
- schemas/ — JSON Schemas for AgentProfile, RunTrace and Finding
- pyproject.toml — package metadata and dependencies (pydantic, zstandard)
