# PLE Engineering Agent

An open-source agent harness for Kaggle's
[Agent Harness on Physical-Engineering's Last Exam (PLE)](https://www.kaggle.com/competitions/physical-engineerings-last-exam)
competition, built by a power-utility engineer. Developed and evaluated locally on a single laptop, with no
paid cloud compute or API usage for the reported experiments.

## Project overview

The harness is Google's `minimal` sample (one model loop with shell and file tools) plus additions in
`harness.py`, each added only after a dev-set run showed a concrete failure and measured on the same tasks.
Nothing in the harness names a task: deliverable paths, file names, sheets and columns are read from each
task's own instruction.

- **MCP tools (V4):** the task's applications (documents, spreadsheets, mail, OpenProject) offered as tools.
- **Context compaction (V2):** older tool outputs and file-writing arguments shortened once a prompt passes 44k tokens.
- **Deliverable checkpoints (V8):** at 30 % and 60 % of the time and with ~15 % left, a missing deliverable triggers "write a complete first version now".
- **Objective completion gate (V1, rebuilt in V6):** before accepting "done", the deliverables are inspected in the task container for objective defects only.
- **Standing rules and loop detector (V6):** never invent, randomise or pad values; follow the instruction's format literally; a file rewritten three times without being run triggers a note.

Development setup: **Gemma 4 26B A4B** (local development model; `submission.yaml` targets `google-cloud/gemini-4-neon` for Stage 2, not yet tested live), run locally as a
4-bit GGUF (Q4_K_M) with llama.cpp on an RTX 4060 Laptop GPU (8 GB) + 32 GB RAM, expert weights on the CPU
(`--n-cpu-moe`), 128k-token context, behind the kit's LiteLLM proxy.

## Local setup

- **Hardware:** Intel Core i9-13900HX, 32 GB RAM, NVIDIA RTX 4060 Laptop GPU (8 GB).
- **WSL2 (`.wslconfig`):** `memory=24GB`, `processors=16`, `swap=8GB`; Docker Desktop and the official kit.
- **Model server:** llama.cpp build b11669. Command used (PowerShell, `<model.gguf>` is the Q4_K_M file):

```
llama-server.exe -m <model.gguf> --alias gemma-4-26b -ngl 99 --n-cpu-moe 99 -c 131072 -fa on -ctk q8_0 -ctv q8_0 --jinja --host 0.0.0.0 --port 8080 -np 1 -b 4096 -ub 2048
```

`--host 0.0.0.0` lets the containers reach the server; use it only on a trusted network.

- **Judge:** the same model behind the kit's LiteLLM proxy. From 8 Dec it ran with thinking disabled
  (`gemma-4-26b-nothink`), no proxy retries and an 840 s request timeout. Earlier runs (B0 to V7 and the
  cross-model test) were judged before this change.

## Safety boundary

| The harness does | The harness does not |
|---|---|
| Check that deliverables exist, open, and sit at the required path | Check that a number, clause or conclusion is correct |
| Check for named sheets and columns and for placeholder text | Calculate, size or select equipment |
| Tell the model not to invent or randomise values | Guarantee that the model obeys |

A file that passes the checks can still be badly wrong. Engineering output needs review by a qualified engineer.

## Benchmark results (final dev-set run)

Run of 8–10 Dec 2026: harness V8, Gemma 4 26B A4B (local), one trial per task. No custom time budget
(`TIME_BUDGET_MIN`) was configured; each task remained subject to the kit's 6-hour agent limit.
Local judge: the same Gemma-based model with thinking mode disabled. The organisers re-score with the
official judge, so these figures rank versions against each other; they are not a forecast of official scores.
Scores are on a 0–1 scale; each mean is the unweighted arithmetic mean of per-task scores (every task
weighted equally, as in the kit's dev score), rounded to three decimals.

| Task group | Tasks | Mean score |
|---|---|---|
| All dev tasks | 29 | **0.091** |
| Rubric tasks (reviews, memos, replies) | 14 | 0.156 |
| Checks and checks-judge tasks (calculations) | 15 | 0.030 |

The five highest individual task scores in this run: solar-witness-test-package 0.313, les-mesh-resolution 0.280,
pre-application-capacity-response 0.231, footing-settlement-verification 0.210, fire-test-validation-memo 0.178.
Four tasks reached the 6-hour limit. The kit's `artifacts` check found deliverable files for 28 of the 29
tasks (`artifacts/`); one task folder was empty and scores 0. Having files does not imply a good score.

## Version history

Each version is its own commit, except V3 and V5, which were committed together (V3 is listed first).
Scores are single local runs on the tasks named; repeat runs moved calculation-task scores by up to about ±0.05.

| Version | Change | Why (the failure that motivated it) | Measured result |
|---|---|---|---|
| B0 | Do not send `reasoning_effort` to Gemma/Llama models | Gemma has no reasoning levels; the request failed with HTTP 400 | wind 0, conveyance 0 |
| V1 | Completion gate: check the deliverables named in the instruction (path, expected files, empty sheets, placeholders, stub reports) and send the model back while time remains | B0 stopped after ~40 of 360 minutes with placeholder or misplaced deliverables | wind 0, conveyance 0.076 |
| V2 | Context compaction above 44k prompt tokens; compact first on an overflow error | V1 died on a 65,580-token request; most history was the agent's own file-writing arguments | wind 0, conveyance 0.054; input tokens −73 % |
| V4 | MCP tools, adapted from Google's `custom-openai` sample: direct tools when the set is small, else `mcp_find` / `mcp_call` | `minimal` has no MCP client; 13 of 29 dev tasks keep project data in task applications | kit `mcp` check passes |
| V3 | Register note: one register row per applied requirement, citing the clause read | Graders forfeit hard-constraint credit when the governing clause is not registered | measured together with V5 |
| V5 | Sharper gate: `.docx` text length, CSV row counts, zip layout; compaction cooldown | Spec `.docx` stubs (~170 characters) and a zip with full folder paths scored 0 unnoticed | six-task mean 0.003 for the combined V3/V5 configuration; two 6-h timeouts (see V6 for the subsequent changes) |
| V6 | Objective gate only (missing, unreadable or misplaced files, zip layout, placeholder/dummy text, sheets and columns the instruction names); no-fabrication rule; edit-loop detector; random-number warning; at most 4 gate rounds | With V5, Gemma met the counting checks instead of the task: random coordinates, boilerplate padding, one script rewritten for hours | six-task mean 0.042, no timeouts; backfeed 0.115 in both V6 runs (and again with V8) |
| V7 | Optional time budget `TIME_BUDGET_MIN` (unset in this entry) | Needed for the score-vs-cost sweep | 60 min ≈ 180 min ≈ 6 h within noise (3 tasks) |
| V8 | Deliverable checkpoints at 30 %, 60 % and ~15 % left | 3 of 4 new calculation tasks ended with no submission at all | final run above; cooling-water 0 → 0.058 |

## Cross-model evaluation

The V6 harness, unchanged, on a second model family: **gpt-oss-20b** (MXFP4, llama.cpp, `openai-compatible`
entry used locally only), graded by the same local Gemma-based judge. The `submission`, `build`, `model`,
`listen`, `smoke` and `mcp` checks passed.
These small, unequal trial counts are exploratory and do not support a statistically reliable model ranking.

| Task | Gemma 4 26B (V6 trials) | gpt-oss-20b (1 trial) |
|---|---|---|
| backfeed-energization-reply | 0.115 (2 trials) | 0.016 |
| permission-to-operate-memo | 0.045–0.114 (2 trials) | 0.045 |
| lv-cable-sizing | 0.000 (2 trials) | 0.002 |
| mv-conveyance-study | 0.000–0.056 (2 trials) | 0.000 |

## Kaggle writeup

Link to be added after publication.

## Future Work: Distribution Utility Engineering Intelligence

The current harness focuses on reliable AI task execution, engineering document analysis and deliverable
validation. Future exploration could extend this foundation toward distribution utility engineering
applications, including technical specification reviews, electrical design validation, smart metering and
AMI workflows, and distribution network analysis.

Potential development areas include integration with independent engineering calculation tools,
utility-specific technical standards, structured engineering data sources, and traceable human approval
workflows.

These are potential future applications, not capabilities demonstrated by the current benchmark.

| Level | Scope | Status |
|---|---|---|
| 1 | Document review and correspondence, with an engineer approving | Partly shown; scores are low |
| 2 | Calculations done by independent engineering tools that the agent calls | Not built |
| 3 | Utility workflows with standards, data sources and traceable approvals | Not built |

## Reproducibility and license

- `serve.py`, `harness.py`, `taskbridge.py`, `submission.yaml`: the harness as submitted.
- `artifacts/`: the deliverables of the final dev-set run (29 tasks).
- `local-tools/`: the scripts used to run the dev set on one laptop (local model and judge, task images,
  app start-up checks, the budget sweep and the cross-model test). They are not part of the harness.
- Compute/API cost: $0 in paid cloud compute or API usage for the reported experiments. Runs used locally
  owned hardware; electricity and hardware costs are excluded.

**Credits.** This harness starts from `sample_submissions/minimal` in
[google-research/ple](https://github.com/google-research/ple) (Apache License 2.0, Copyright Google LLC).
The MCP client in `harness.py` (V4) is adapted from `sample_submissions/custom-openai` in the same
repository (Apache License 2.0). Local serving used [llama.cpp](https://github.com/ggml-org/llama.cpp).
The PLE benchmark: Han et al., *PLE: Physical-Engineering's Last Exam*, 2026, arXiv:2610.30537.

**License.** Apache License 2.0 — see [LICENSE](LICENSE) (the same license text as google-research/ple, which
ships no NOTICE file). Upstream attribution is given above, and the Google copyright headers in `serve.py` and `taskbridge.py` are kept.
`serve.py` is modified from Google's `minimal` sample; the changes for V1 to V8 are marked with `# V<n>` comments. The first fix (B0: no `reasoning_effort` for Gemma and Llama models) has an explanatory comment but no version marker.
`taskbridge.py` is unchanged.
