#!/usr/bin/env bash
# PLE: give each pre-built task image (prebuild-<task>) the exact tag eval/run.py looks for
# (plebench-task-<task>:<first 20 hex of the environment folder's tree sha256>), so the kit reuses it.
for t in "$@"; do
  ENV=$(ls -d ~/.cache/plebench/tasks/*/tasks/$t/environment 2>/dev/null | head -1)
  [ -z "$ENV" ] && { echo "== $t: not downloaded"; continue; }
  H=$(python3 - "$ENV" <<'PY'
import hashlib, pathlib, sys
f = pathlib.Path(sys.argv[1])
files = sorted((p.relative_to(f).as_posix(), p) for p in f.rglob("*") if p.is_file() and not p.is_symlink())
listing = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {rel}\n" for rel, p in files if "__pycache__" not in rel.split("/"))
print(hashlib.sha256(listing.encode()).hexdigest()[:20])
PY
)
  TAG="plebench-task-$t:$H"
  if docker image inspect "$TAG" >/dev/null 2>&1; then echo "== $t: $TAG already exists"; 
  elif docker image inspect "prebuild-$t" >/dev/null 2>&1; then docker tag "prebuild-$t" "$TAG" && echo "== $t: tagged $TAG";
  else echo "== $t: no prebuild-$t image - run prebuild_task_images.sh first"; fi
done
