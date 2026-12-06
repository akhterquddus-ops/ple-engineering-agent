#!/usr/bin/env bash
# PLE score-vs-cost sweep (local only): copies of the entry that differ ONLY in TIME_BUDGET_MIN.
# Usage: make_budget_entries.sh 20 60 180   -> ~/ple-work/my-harness-b20, -b60, -b180
set -e
SRC=~/ple-work/my-harness
for B in "$@"; do
  DST=~/ple-work/my-harness-b$B; rm -rf "$DST"; mkdir -p "$DST"
  (cd "$SRC" && git ls-files -z | xargs -0 -I{} cp --parents {} "$DST/")
  python3 - "$DST/submission.yaml" "$B" <<'PY'
import re, sys
p, b = sys.argv[1], sys.argv[2]; s = open(p).read()
s = re.sub(r"(?m)^name:.*$", f"name: akhtar-ple-b{b}", s)
if re.search(r"(?m)^env:", s):
    s = re.sub(r"(?m)^env:\s*$", f'env:\n  TIME_BUDGET_MIN: "{b}"', s)
else:
    s = s.rstrip("\n") + f'\nenv:\n  TIME_BUDGET_MIN: "{b}"\n'
open(p, "w").write(s)
PY
  echo "== $DST"; grep -A2 "^env:" "$DST/submission.yaml"
done
