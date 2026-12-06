#!/usr/bin/env bash
# PLE cross-model test (local only): a copy of the entry that runs the SAME harness on gpt-oss-20b
# served by llama-server on Windows (port 8081). The real entry (my-harness, google-cloud/gemma-4-26b) is unchanged.
# Run with: --model-base-url http://localhost:8081/v1 (kit check and eval/run.py); the file holds a placeholder https URL as the kit requires.
set -e
SRC=~/ple-work/my-harness; DST=~/ple-work/my-harness-gptoss
rm -rf "$DST"; mkdir -p "$DST"
(cd "$SRC" && git ls-files -z | xargs -0 -I{} cp --parents {} "$DST/")
cd "$DST"
python3 - <<'PY'
import re
p = "submission.yaml"; s = open(p).read()
s = re.sub(r"(?m)^name:.*$", "name: akhtar-ple-gptoss", s)
s = re.sub(r"(?m)^model_api:.*$", "model_api: openai-compatible/gpt-oss-20b\nmodel_base_url: https://llm.example.org/v1", s)
open(p, "w").write(s)
PY
grep -q "^MODEL_API_KEY=" ~/ple-work/local.env || echo "MODEL_API_KEY=unused-local-llama" >> ~/ple-work/local.env
echo "== entry: $DST"; grep -E "^(name|model_api|model_base_url):" submission.yaml
diff <(cd "$SRC" && cat serve.py harness.py) <(cat serve.py harness.py) >/dev/null && echo "== harness code identical to my-harness"
