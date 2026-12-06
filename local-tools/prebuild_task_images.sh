#!/usr/bin/env bash
# PLE: build task images one at a time, no time limit, full logs, up to 4 attempts each
# (finished steps are cached, so a retry continues where the last attempt stopped), then tag them for the kit.
# Usage: bash prebuild_task_images.sh task1 task2 ...
for t in "$@"; do
  ENV=$(ls -d ~/.cache/plebench/tasks/*/tasks/$t/environment 2>/dev/null | head -1)
  [ -z "$ENV" ] && { echo "== $t: not downloaded yet (run eval once first)"; continue; }
  for attempt in 1 2 3 4; do
    echo "== $t: attempt $attempt started $(date +%H:%M) (log: ~/ple-work/build-$t.log)"
    DOCKER_BUILDKIT=1 docker build --progress=plain -t prebuild-$t "$ENV" > ~/ple-work/build-$t.log 2>&1
    rc=$?
    if [ $rc -eq 0 ]; then echo "== $t: OK at $(date +%H:%M)"; break; fi
    echo "== $t: attempt $attempt FAILED (exit $rc) at $(date +%H:%M):"
    grep -i -E "error|failed|timed out|no such host" ~/ple-work/build-$t.log | tail -3 | cut -c1-250
    sleep 60
  done
done
bash /mnt/c/Akhtar-Works/PLE-Engineering-Agent/tools/tag_task_images.sh "$@"
