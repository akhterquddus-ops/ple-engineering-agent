#!/usr/bin/env bash
# PLE: copy the small diagnostic files of a run into the Windows PLE folder (diag/<run>/<task>/) for analysis. Read-only on the run.
cd ~/ple-work/ple/runs || exit 1
RUN=${1:-$(ls -td akhtar-ple-*/ | head -1)}; RUN=${RUN%/}
OUT=/mnt/c/Akhtar-Works/PLE-Engineering-Agent/diag/$RUN
mkdir -p "$OUT"; cp "$RUN/results.json" "$OUT/" 2>/dev/null
for t in "$RUN"/attempt1/jobs/dev/*/; do
  name=$(basename "$t"); task=${name%%__*}; D="$OUT/$task"; mkdir -p "$D"
  cp "$(find "$RUN/tasks" -path "*$task*" -name instruction.md | head -1)" "$D/instruction.md" 2>/dev/null
  tm=$(find "$RUN/tasks/$task" -name task.md 2>/dev/null | head -1); [ -n "$tm" ] && cp "$tm" "$D/task.md"
  (cd "$RUN/tasks/$task" 2>/dev/null && find . -maxdepth 4 | head -200) > "$D/task_tree.txt"
  cp "$t/result.json" "$D/result.json" 2>/dev/null
  cp "$t/deliverables/final_message.md" "$D/final_message.md" 2>/dev/null
  cp "$t/agent/serve.log" "$D/serve.log" 2>/dev/null
  for f in "$t"/agent/*.txt; do tail -c 60000 "$f" > "$D/transcript_tail.txt"; done
  ls -laR "$t/verifier" > "$D/verifier_ls.txt" 2>/dev/null
  mkdir -p "$D/verifier"; find "$t/verifier" -type f -size -2M -exec cp {} "$D/verifier/" \; 2>/dev/null
  find "$t/deliverables" -name '*.zip' | while read z; do python3 -m zipfile -l "$z"; done > "$D/zip_listing.txt" 2>&1
  find "$t/deliverables" -type f -size -5M -name '*.zip' -exec cp {} "$D/" \; 2>/dev/null
done
echo "copied to: $OUT"; find "$OUT" -type f | sed "s#$OUT/##" | sort
