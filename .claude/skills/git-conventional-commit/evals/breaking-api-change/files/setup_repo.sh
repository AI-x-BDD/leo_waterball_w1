#!/usr/bin/env bash
# 英文歷史、有 scope 慣例的函式庫；staged 改了公開函式的回傳格式
set -eu
git init -q -b main .
git config user.name "Test User"; git config user.email "test@example.com"
mkdir -p userlib
cat > userlib/api.py <<'PY'
_USERS = [{"id": i, "name": f"user{i}"} for i in range(1, 101)]


def list_users():
    """Return all users as a list."""
    return list(_USERS)
PY
git add . && git commit -qm "feat(api): add list_users"
echo '__version__ = "1.4.0"' > userlib/__init__.py && git add . && git commit -qm "build: set version 1.4.0"
git commit -q --allow-empty -m "fix(api): return a copy instead of the internal list"
git commit -q --allow-empty -m "docs(readme): document list_users"
# staged：list_users 改為分頁，回傳 dict
cat > userlib/api.py <<'PY'
_USERS = [{"id": i, "name": f"user{i}"} for i in range(1, 101)]


def list_users(page_size=20, cursor=0):
    """Return one page of users.

    Returns a dict: {"items": [...], "next_cursor": int | None}.
    """
    items = _USERS[cursor:cursor + page_size]
    nxt = cursor + page_size if cursor + page_size < len(_USERS) else None
    return {"items": items, "next_cursor": nxt}
PY
git add userlib/api.py
