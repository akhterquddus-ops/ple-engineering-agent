#!/usr/bin/env bash
# PLE: one-time switch of the proxy's gemma-4-26b route from AI Studio (16k TPM free tier) to local llama-server.
cd ~/ple-work
CFG=free_proxy/config.yaml
[ -f $CFG.aistudio.bak ] || cp $CFG $CFG.aistudio.bak
sed -i 's#^  - {model_name: gemma-4-26b, .*#  - {model_name: gemma-4-26b, litellm_params: {model: openai/gemma-4-26b, api_base: os.environ/LLAMA_API_BASE, api_key: none}}#' $CFG
grep -n "gemma-4-26b" $CFG
bash /mnt/c/Akhtar-Works/PLE-Engineering-Agent/tools/start_proxy.sh
