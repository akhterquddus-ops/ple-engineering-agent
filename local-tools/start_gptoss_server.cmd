@echo off
REM PLE cross-model test: serve gpt-oss-20b on port 8081 (close the Gemma llama-server window first: one GPU).
cd /d C:\Akhtar-Works\PLE-Engineering-Agent\tools
llama.cpp\llama-server.exe -m models\gpt-oss-20b-MXFP4.gguf --host 0.0.0.0 --port 8081 -ngl 99 --n-cpu-moe 99 -fa on -c 131072 --jinja --alias gpt-oss-20b
