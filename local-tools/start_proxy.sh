#!/usr/bin/env bash
# PLE: (re)start the local model proxy on :4000.
# gemma-4-26b is routed to llama-server on Windows (port 8080); the Windows host IP is found fresh each time.
cd ~/ple-work
pkill -f "free_proxy/config.yaml" 2>/dev/null && echo "stopped old proxy" && sleep 3
set -a; source ~/ple-work/local.env; set +a
export LLAMA_API_BASE="http://$(ip route show default | awk '{print $3}'):8080/v1"
echo "LLAMA_API_BASE=$LLAMA_API_BASE"
setsid nohup ~/ple-work/free_proxy/start.sh > ~/ple-work/proxy.log 2>&1 < /dev/null &
for i in $(seq 1 60); do curl -s localhost:4000/health/liveliness >/dev/null && echo "proxy up" && break; sleep 3; done
echo "--- test through the proxy (gemma-4-26b -> llama-server):"
curl -s --max-time 300 http://localhost:4000/v1/chat/completions -H "Authorization: Bearer $MODEL_PROXY_KEY" -H "Content-Type: application/json" \
  -d '{"model":"gemma-4-26b","max_tokens":400,"messages":[{"role":"user","content":"Reply with the word OK."}]}' \
  | python3 -c "import sys,json; r=json.load(sys.stdin); print('reply:', (r.get('choices') or [{}])[0].get('message',{}).get('content'), '| error:', r.get('error'))"
