# Local tools (how the results were produced)

Scripts used to run the PLE dev set on one laptop at no cost (Windows 11 + WSL2 Ubuntu + Docker Desktop,
Gemma 4 26B A4B via llama.cpp, LiteLLM proxy copied from the kit). They are not part of the harness.
No keys, task files or model weights are stored here; keys live in a local env file outside the repository.

- `start_proxy.sh`, `use_local_gemma.sh`, `fix_judge.sh`, `test_llama.sh`: local model and judge setup
- `prebuild_task_images.sh`, `tag_task_images.sh`, `use_prebuilt.sh`: build task images once and start tasks from them
- `prepare_tasks.py`, `prepare_all_tasks.sh`, `verify_app_tasks.sh`, `test_app_start.sh`: prepare all 29 dev tasks and verify app startup
- `collect_diag.sh`: copy a run's small diagnostics for analysis (output stays local)
- `make_gptoss_entry.sh`, `start_gptoss_server.cmd`: cross-model test with gpt-oss-20b
- `make_budget_entries.sh`: entry copies for the score-vs-cost (time budget) sweep
