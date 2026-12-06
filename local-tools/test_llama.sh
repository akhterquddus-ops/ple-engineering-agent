#!/usr/bin/env bash
# PLE: check that Ubuntu (WSL) can reach llama-server on Windows, and that Gemma calls tools.
WINIP=$(ip route show default | awk '{print $3}')
echo "Windows host IP: $WINIP"
echo "--- /v1/models:"
curl -s --max-time 5 "http://$WINIP:8080/v1/models" | head -c 200; echo
echo "--- tool-call test (may take ~1 min):"
curl -s --max-time 300 "http://$WINIP:8080/v1/chat/completions" -H "Content-Type: application/json" -d '{"model":"gemma-4-26b","max_tokens":1500,"messages":[{"role":"user","content":"What is the voltage drop on a 2 km three-phase 477 AAC feeder carrying 300 A at 13.8 kV? Use the run_python tool to calculate it."}],"tools":[{"type":"function","function":{"name":"run_python","description":"Run Python code and return stdout","parameters":{"type":"object","properties":{"code":{"type":"string"}},"required":["code"]}}}]}' \
 | python3 -c "import sys,json; r=json.load(sys.stdin); c=r['choices'][0]; print('finish_reason:', c['finish_reason']); print('tool_calls:', json.dumps(c['message'].get('tool_calls'), indent=1)[:700]); print('speeds:', {k: round(v,1) for k,v in r.get('timings',{}).items() if 'per_second' in k})"
