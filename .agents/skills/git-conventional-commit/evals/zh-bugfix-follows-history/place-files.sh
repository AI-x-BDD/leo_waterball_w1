#!/usr/bin/env bash
# 在目前目錄建立測試用 git repo（直接執行，不把腳本本身複製進 repo）
set -eu
bash "$(dirname "$0")/files/setup_repo.sh"
