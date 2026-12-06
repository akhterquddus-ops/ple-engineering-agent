#!/usr/bin/env bash
# PLE: re-check the app tasks' health checks correctly (prepare_all_tasks.sh flattened the multi-line
# health-check command to one line, which broke its Python part, so every app task "failed").
# For each task in ~/ple-work/tasks-plan.json with a health check and a built image: run the task's exact
# health-check command in its image (<= 15 min); if it passes, start that task from the image (use_prebuilt.sh).
# Usage: verify_app_tasks.sh [task ...]   (default: all app tasks)   Summary: ~/ple-work/verify-summary.txt
T=/mnt/c/Akhtar-Works/PLE-Engineering-Agent/tools; W=~/ple-work; mkdir -p $W/build/hc
python3 - $W/tasks-plan.json $W/build/hc "$@" <<'PY'
import json, sys, pathlib
plan, out, only = json.load(open(sys.argv[1])), pathlib.Path(sys.argv[2]), set(sys.argv[3:])
for p in plan:
    if p["healthcheck"] and (not only or p["task"] in only):
        (out / f"{p['task']}.sh").write_text(p["healthcheck"])
        (out / f"{p['task']}.tag").write_text(p["tag"])
PY
SUM=$W/verify-summary.txt; echo "task | image start | health check" > $SUM
for f in $W/build/hc/*.sh; do
  TASK=$(basename $f .sh); TAG=$(cat $W/build/hc/$TASK.tag)
  if ! docker image inspect "$TAG" >/dev/null 2>&1; then echo "$TASK | no | no image" | tee -a $SUM; continue; fi
  docker rm -f ple-verify >/dev/null 2>&1
  docker run -d --name ple-verify --cpus 4 -m 12g "$TAG" sleep infinity >/dev/null
  docker cp "$f" ple-verify:/tmp/hc.sh
  S=$(date +%s); H="FAILED after 900 s"
  while [ $(( $(date +%s) - S )) -lt 900 ]; do
    if docker exec ple-verify bash /tmp/hc.sh >/dev/null 2>&1; then H="passed after $(( $(date +%s) - S )) s"; break; fi
    sleep 10
  done
  docker exec ple-verify bash -c 'tail -40 /tmp/apps_start.log 2>/dev/null' > $W/build/$TASK.apps.log 2>&1
  docker rm -f ple-verify >/dev/null 2>&1
  OK=no; [[ "$H" == passed* ]] && bash $T/use_prebuilt.sh "$TASK" >/dev/null 2>&1 && OK=yes
  echo "$TASK | $OK | $H" | tee -a $SUM
done
cat $SUM
