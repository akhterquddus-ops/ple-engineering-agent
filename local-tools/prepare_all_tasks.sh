#!/usr/bin/env bash
# PLE: unattended preparation of all 29 dev tasks for the final run (no model, no GPU needed).
#  1. download every task (kit's own code)        2. build each distinct environment image once (3 tries)
#  3. give each task the kit's image tag            4. app tasks: run the task's own health check in the image (<= 15 min)
#  5. tasks that pass: start from the image (use_prebuilt.sh)   6. summary -> ~/ple-work/prepare-summary.txt
# Safe to re-run: finished images are skipped. Log: ~/ple-work/prepare-all.log
export PATH="$HOME/.local/bin:$PATH"
T=/mnt/c/Akhtar-Works/PLE-Engineering-Agent/tools
W=~/ple-work; mkdir -p $W/build
cd $W/ple || exit 1
echo "== $(date '+%F %T') downloading tasks"
uv run python $T/prepare_tasks.py $W/local.env $W/tasks-plan.json || { echo "download failed"; exit 1; }
SUM=$W/prepare-summary.txt; echo "task | grading | image | build | health check" > $SUM
python3 - $W/tasks-plan.json > $W/tasks-plan.tsv <<'PY'
import json, sys
for p in json.load(open(sys.argv[1])):
    print("\t".join([p["task"], p["grading"], p["env"], p["tag"], p["hash"], (p["healthcheck"] or "").replace("\t", " ").replace("\n", " ")]))
PY
declare -A BUILT
while IFS=$'\t' read -r TASK GRADING ENV TAG HASH HC; do
  echo "== $(date '+%F %T') $TASK ($GRADING) env $HASH"
  REF=${BUILT[$HASH]:-}
  if docker image inspect "$TAG" >/dev/null 2>&1; then BSTAT="exists"
  elif [ -n "$REF" ]; then docker tag "$REF" "$TAG" && BSTAT="same env as ${REF%%:*}"
  else
    BSTAT="FAILED"
    for i in 1 2 3; do
      S=$(date +%s)
      if DOCKER_BUILDKIT=1 docker build --progress=plain -t "$TAG" "$ENV" > $W/build/$TASK.log 2>&1; then
        BSTAT="built in $(( $(date +%s) - S )) s (try $i)"; break; fi
      echo "   build try $i failed: $(tail -2 $W/build/$TASK.log | tr '\n' ' ' | cut -c1-200)"; sleep 60
    done
    SUS=$(grep -aciE "^#[0-9]+ [0-9.]+ (E: |error:|unable to locate|could not resolve|failed to fetch)" $W/build/$TASK.log)
    [ "$SUS" -gt 0 ] 2>/dev/null && BSTAT="$BSTAT; $SUS suspicious lines in build log"
  fi
  docker image inspect "$TAG" >/dev/null 2>&1 && BUILT[$HASH]=$TAG
  HSTAT="none (no apps)"
  if [ -n "$HC" ] && docker image inspect "$TAG" >/dev/null 2>&1; then
    docker rm -f ple-prep >/dev/null 2>&1
    docker run -d --name ple-prep --cpus 4 -m 12g "$TAG" sleep infinity >/dev/null
    S=$(date +%s); HSTAT="FAILED after 900 s"
    while [ $(( $(date +%s) - S )) -lt 900 ]; do
      if docker exec ple-prep bash -c "$HC" >/dev/null 2>&1; then HSTAT="passed after $(( $(date +%s) - S )) s"; break; fi
      sleep 10
    done
    docker exec ple-prep bash -c 'tail -40 /tmp/apps_start.log 2>/dev/null' > $W/build/$TASK.apps.log 2>&1
    docker rm -f ple-prep >/dev/null 2>&1
  fi
  OK=no
  if docker image inspect "$TAG" >/dev/null 2>&1 && [[ "$HSTAT" != FAILED* ]]; then
    bash $T/use_prebuilt.sh "$TASK" >/dev/null 2>&1 && OK=yes
  fi
  echo "$TASK | $GRADING | $OK | $BSTAT | $HSTAT" | tee -a $SUM
done < $W/tasks-plan.tsv
echo "== $(date '+%F %T') done"; echo; cat $SUM
