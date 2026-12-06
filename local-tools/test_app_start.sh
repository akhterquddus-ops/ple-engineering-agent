#!/usr/bin/env bash
# PLE: time how long a task's apps take to start inside its prebuilt image,
# outside Harbor (Harbor allows 600 s start period + 24 x 5 s retries ~ 12 min).
# Usage: test_app_start.sh <task> <world-id>     Read-only on the task; removes its test container at the end.
T=${1:-pre-application-capacity-response}
W=${2:-ee-w014-aln-108-pre-application-capacity-response-2e4b4edc}
IMG=$(docker images --format "{{.Repository}}:{{.Tag}}" | grep "^plebench-task-$T:" | head -1)
echo "== resources: WSL $(nproc) CPUs, $(free -g | awk '/Mem:/{print $2" GB RAM, "$7" GB free"}')"
echo "== image: $IMG"
docker rm -f ple-apptest >/dev/null 2>&1
docker run -d --name ple-apptest --cpus 4 -m 12g "$IMG" sleep infinity >/dev/null || exit 1
docker exec -d ple-apptest bash -c "nohup /app/tools/start.sh $W >/tmp/apps_start.log 2>&1 </dev/null"
S=$(date +%s)
while :; do
  sleep 30; E=$(( $(date +%s) - S ))
  if docker exec ple-apptest grep -qxF "Startup complete!" /tmp/apps_start.log 2>/dev/null; then
    echo "== Startup complete after ${E} s"; break; fi
  echo "-- ${E} s: $(docker exec ple-apptest tail -1 /tmp/apps_start.log 2>/dev/null | cut -c1-150)   | $(docker stats --no-stream --format '{{.CPUPerc}} cpu, {{.MemUsage}}' ple-apptest)"
  [ $E -ge ${MAXSEC:-1800} ] && { echo "== NOT started after $E s"; break; }
done
echo "== last 25 lines of the apps' start log:"
docker exec ple-apptest tail -25 /tmp/apps_start.log | cut -c1-200
OUT=/mnt/c/Akhtar-Works/PLE-Engineering-Agent/diag/app-start-$T.log
docker cp ple-apptest:/tmp/apps_start.log "$OUT" 2>/dev/null && echo "== full start log copied to $OUT"
echo "== error-like lines:"; grep -aiE "error|fail|denied|refused|timed? ?out|429|traceback|not found|exception" "$OUT" | grep -v '"POST /mcp/ HTTP/1.1" 404' | head -25 | cut -c1-220
docker rm -f ple-apptest >/dev/null
