# PLE Engineering Agent

An open-source agent harness for Kaggle's
[Agent Harness on Physical-Engineering's Last Exam (PLE)](https://www.kaggle.com/competitions/physical-engineerings-last-exam)
competition, built by a power-utility engineer.

**Status (7 Dec 2026):** V8. The harness is Google's `minimal` sample plus one fix; improvements are
added one at a time and measured on the PLE dev tasks.

## Model setup used for development

- Model: **Gemma 4 26B A4B** (`google-cloud/gemma-4-26b` in `submission.yaml`), run locally as a 4-bit
  GGUF (Q4_K_M) with llama.cpp on an RTX 4060 Laptop GPU (8 GB) + 32 GB RAM, expert weights on the CPU
  (`--n-cpu-moe`), 64k-token context.
- The kit's LiteLLM model proxy routes `gemma-4-26b` to the local llama.cpp server.
- Judge for rubric tasks during development: the same local model (organizers re-score with the official judge).

## Changes from the starting sample

| Version | Change | Why |
|---|---|---|
| B0 | Do not send `reasoning_effort` to Gemma/Llama models | Gemma has no reasoning levels; the request failed with HTTP 400 |
| V1 | Completion gate (`harness.py`): before accepting "done", check the deliverables named in the instruction (exists at the exact path, expected files present, no empty sheets / placeholder values / stub reports) and send the model back while time remains | B0: the model stopped after ~40 of 360 minutes with a placeholder or misplaced deliverable |
| V2 | Context compaction (`harness.py`): once a prompt passes 44k tokens, shorten older tool outputs, old tool-call arguments (files already on disk) and old reasoning; on an overflow error compact first | V1: the structural task died on a 65,580-token request; `minimal` only cuts long tool *results*, but most history was the agent's own file-writing arguments |
| V4 | MCP tools (`harness.py`, adapted from Google's `custom-openai` sample): connect to the task's MCP servers (documents, spreadsheets, email, CAD) and offer their tools - directly when small, otherwise via `mcp_find`/`mcp_call` with a name catalog | `minimal` has no MCP client; 13 of 29 dev tasks keep project data in task applications |
| V5 | Sharper gate: read `.docx` text, count CSV rows, flag zip files stored under workspace folders; compaction cooldown (compact again only after +8k tokens) | Electrical runs: 6 spec `.docx` stubs (~170 characters each) and a zip with full folder paths both scored 0 without the gate noticing; one task compacted 79 times |
| V3 | Register discipline: when the instruction asks for a requirements register, remind the model to file one row per applied requirement citing the document and clause it read; the gate counts register rows | Graders forfeit hard-constraint credit when the governing clause is not registered; runs filed 1-5 rows |
| V6 | Checks a weak model cannot game: the gate keeps only objective defects (missing, unreadable or misplaced files, zip layout, placeholder/dummy text, sheets and columns the instruction names) and sends the model back to the instruction's own format rules; standing rule never to invent, randomise or pad; edit-loop detector; random-number warning; at most 4 gate rounds; compaction keeps fewer recent messages once the history is large | With V5, Gemma met the counting checks instead of the task: random coordinates to pass a 'constant column' check, boilerplate to pass a length check, one script rewritten for hours (mv 0.076 -> 0 with a 6-h timeout) |
| V7 | Optional time budget: `TIME_BUDGET_MIN` brings the session deadline forward so the wrap-up, gate and compaction work to a shorter limit; unset = unchanged | Needed for the score-vs-cost sweep (time and tokens per task vs score) |
| V8 | Deliverable checkpoints: at 30 % and 60 % of the time and with ~15 % left, if the deliverable paths the instruction names do not exist yet, tell the model to write a complete first version now and improve it in place | First look at 8 new tasks: 3 calculation tasks ended with no submission at all (still exploring at the time limit; the wrap-up turns tools off) |

## Credits

This harness starts from `sample_submissions/minimal` in
[google-research/ple](https://github.com/google-research/ple) (Apache License 2.0, Copyright Google LLC).
The MCP client in `harness.py` (V4) is adapted from `sample_submissions/custom-openai` in the same repository (Apache License 2.0).
The PLE benchmark: Han et al., *PLE: Physical-Engineering's Last Exam*, 2026, arXiv:2610.30537.

## License

Apache License 2.0 — see [LICENSE](LICENSE).
