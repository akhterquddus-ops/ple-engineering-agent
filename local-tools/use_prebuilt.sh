#!/usr/bin/env bash
# PLE (local runs only): make Harbor start a task from the image we already built,
# instead of re-running `docker compose build` on every attempt (which ate the
# 60-min environment-start limit for app tasks). Adds
#   docker_image = "plebench-task-<task>:<hash>"
# under [environment] in the CACHED task.toml (backup: task.toml.orig).
# The image is built from the same environment/ folder, so the task is unchanged.
# Undo:  use_prebuilt.sh --undo <task> ...
UNDO=0; [ "$1" = "--undo" ] && { UNDO=1; shift; }
DIR=$(dirname "$0")
for t in "$@"; do
  ROOT=$(ls -td ~/.cache/plebench/tasks/*/tasks/$t 2>/dev/null | head -1)
  [ -z "$ROOT" ] && { echo "== $t: not downloaded"; continue; }
  TOML="$ROOT/task.toml"
  if [ $UNDO = 1 ]; then
    [ -f "$TOML.orig" ] && cp "$TOML.orig" "$TOML" && echo "== $t: restored original task.toml"; continue
  fi
  bash "$DIR/tag_task_images.sh" "$t" >/dev/null
  H=$(bash "$DIR/tag_task_images.sh" "$t" | grep -o "plebench-task-$t:[0-9a-f]*")
  if [ -z "$H" ] || ! docker image inspect "$H" >/dev/null 2>&1; then
    echo "== $t: no prebuilt image yet - run prebuild_task_images.sh $t first"; continue
  fi
  [ -f "$TOML.orig" ] || cp "$TOML" "$TOML.orig"
  python3 - "$TOML" "$H" <<'PY'
import re, sys, pathlib
p, img = pathlib.Path(sys.argv[1]), sys.argv[2]
lines = p.read_text(encoding="utf-8").splitlines()
out, table, done = [], None, False
for ln in lines:
    m = re.match(r"\s*\[([^\]]+)\]\s*$", ln)
    if m:
        table = m.group(1).strip()
        out.append(ln)
        if table == "environment" and not done:
            out.append(f'docker_image = "{img}"'); done = True
        continue
    if table == "environment" and re.match(r"\s*docker_image\s*=", ln):
        continue
    out.append(ln)
if not done:
    out += ["", "[environment]", f'docker_image = "{img}"']
p.write_text("\n".join(out) + "\n", encoding="utf-8")
PY
  echo "== $t: will start from $H"
  grep -n -A3 "^\[environment\]" "$TOML" | head -5
done
