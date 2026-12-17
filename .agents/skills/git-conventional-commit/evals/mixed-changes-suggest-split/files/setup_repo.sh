#!/usr/bin/env bash
# 英文歷史；staged 中混了新功能、bug 修正和文件更新
set -eu
git init -q -b main .
git config user.name "Test User"; git config user.email "test@example.com"
mkdir -p textkit
cat > textkit/__init__.py <<'PY'
def word_count(text):
    return len(text.split(" "))
PY
echo "# textkit" > README.md
git add . && git commit -qm "feat: add word_count helper"
echo -e "\nUsage: \`word_count(text)\`" >> README.md && git add . && git commit -qm "docs: add usage section"
echo "*.pyc" > .gitignore && git add . && git commit -qm "chore: add gitignore"
# staged：(1) 修 word_count 多個空白時算錯 (2) 新增 slugify (3) README 補文件
cat > textkit/__init__.py <<'PY'
import re


def word_count(text):
    return len(text.split())


def slugify(text):
    """Turn 'Hello World!' into 'hello-world'."""
    text = re.sub(r"[^a-z0-9]+", "-", text.lower())
    return text.strip("-")
PY
echo -e "\n\`slugify(text)\` converts a title into a URL-safe slug." >> README.md
git add .
