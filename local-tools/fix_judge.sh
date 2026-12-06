#!/usr/bin/env bash
# PLE: let verifier containers reach the local judge on Docker Desktop + WSL.
# eval/run.py rewrites a localhost judge to Docker's bridge 172.17.0.1, which does not exist on Docker
# Desktop's WSL backend. host.docker.internal is forwarded to the Windows loopback, and WSL forwards
# Windows localhost:4000 to the proxy. So we point the judge there explicitly.
set -e
cd ~/ple-work
cp local.env local.env.bak
KEY=$(grep '^MODEL_PROXY_KEY=' local.env | cut -d= -f2-)
sed -i '/^JUDGE_MODEL=/d;/^JUDGE_BASE_URL=/d;/^JUDGE_API_KEY=/d' local.env
{ echo "JUDGE_BASE_URL=http://host.docker.internal:4000/v1"; echo "JUDGE_API_KEY=$KEY"; echo "JUDGE_MODEL=gemma-4-26b-judge"; } >> local.env
echo "--- settings now in local.env (names only):"; cut -d= -f1 local.env
echo "--- 1. can a container reach the proxy at host.docker.internal:4000?"
docker run --rm curlimages/curl -s --max-time 10 http://host.docker.internal:4000/health/liveliness || echo "NO - not reachable"
echo; echo "--- 2. does the judge model answer through that address (from a container)?"
docker run --rm curlimages/curl -s --max-time 300 http://host.docker.internal:4000/v1/chat/completions \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"model":"gemma-4-26b-judge","max_tokens":300,"messages":[{"role":"user","content":"Reply with the word OK."}]}' | grep -o '"content":"[^"]*"' | head -1 || echo "NO answer"
