#!/usr/bin/env python3
"""依 Conventional Commits 1.0.0 規範本身（不含 commitlint/Angular 慣例）檢查 commit message。

用法：
    python3 validate_commit_msg.py <訊息檔>
    echo "feat: add x" | python3 validate_commit_msg.py -

結束碼：0 = 沒有 ERROR；1 = 有 ERROR；2 = 用法錯誤。
規則編號對應 https://www.conventionalcommits.org/en/v1.0.0/#specification
"""
import re
import sys

HEADER_RE = re.compile(
    r"^(?P<type>[^\s():!]+)"          # type：不含空白、括號、冒號、驚嘆號
    r"(?:\((?P<scope>[^()]*)\))?"     # 選填 scope
    r"(?P<bang>!)?"                   # 選填 !
    r":(?P<after>.*)$"
)
FOOTER_RE = re.compile(
    r"^(?P<token>BREAKING CHANGE|BREAKING-CHANGE|[A-Za-z0-9][A-Za-z0-9-]*)(?P<sep>: | #)(?P<value>.*)$"
)
BREAKING_ANYCASE_RE = re.compile(r"^\s*breaking[ -]change\s*:", re.IGNORECASE)
SPACED_TOKEN_RE = re.compile(r"^[A-Za-z][A-Za-z0-9]*(?: [A-Za-z][A-Za-z0-9]*)+: \S")
COMMON_TYPES = {
    "feat", "fix", "docs", "style", "refactor", "perf", "test",
    "build", "ci", "chore", "revert",
}


def validate(message: str):
    errors, warnings, info = [], [], []
    lines = message.replace("\r\n", "\n").split("\n")
    while lines and not lines[-1].strip():
        lines.pop()
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines:
        return ["訊息是空的。"], warnings, info

    header = lines[0]
    m = HEADER_RE.match(header)
    if not m:
        if header.startswith('Revert "'):
            errors.append('這是 git revert 的預設訊息，沒有以 type 開頭（規則 1）。'
                          '改用例如 `revert: <原 header>`，並附上被撤銷的 SHA。')
        elif header.startswith("Merge "):
            errors.append("這是 merge commit 的預設訊息。規範不處理 merge commit，"
                          "除非專案要求，否則通常不需要改寫。")
        elif re.match(r"^[^\s():!]+(\([^()]*\))?!?\s+:", header):
            errors.append("type/scope 和冒號之間不可以有空白（規則 1）。")
        elif re.match(r"^[^\s():!]+!\(", header):
            errors.append("`!` 必須緊接在冒號前，例如 `feat(api)!:`，而不是 `feat!(api):`（規則 13）。")
        else:
            errors.append("header 必須是 `<type>[(scope)][!]: <description>` 的格式（規則 1）。")
        return errors, warnings, info

    ctype, scope, bang, after = m.group("type"), m.group("scope"), m.group("bang"), m.group("after")

    if not re.fullmatch(r"[A-Za-z]+(?:-[A-Za-z]+)*", ctype):
        warnings.append(f"type `{ctype}` 看起來不像一個名詞（規則 1）。")
    if ctype.lower() not in COMMON_TYPES:
        warnings.append(f"type `{ctype}` 不在常用清單中。規範允許自訂 type（規則 14），"
                        "但如果是錯字（例如 feet），依規範運作的工具會忽略這個 commit。")
    if scope is not None:
        if not scope.strip():
            errors.append("scope 的括號是空的。沒有 scope 就把括號一起拿掉（規則 4）。")
        elif scope != scope.strip():
            warnings.append("scope 的前後有多餘的空白（規則 4）。")
    if not after.startswith(" "):
        errors.append("冒號後面必須接一個空格（規則 1）。")
    desc = after[1:] if after.startswith(" ") else after
    if not desc.strip():
        errors.append("冒號和空格後面必須有 description（規則 5）。")
    elif desc.startswith(" "):
        warnings.append("description 前面有多餘的空白；description 應該緊接在 `: ` 之後（規則 5）。")

    # body 必須在 header 後空一行
    if len(lines) > 1 and lines[1].strip():
        errors.append("header 和 body（或 footer）之間必須空一行（規則 6、8）。")

    # 切段落（以空行分隔），找出 footer 區塊的起點
    paragraphs, cur = [], []
    for idx, line in enumerate(lines[1:], start=1):
        if line.strip():
            cur.append((idx, line))
        elif cur:
            paragraphs.append(cur)
            cur = []
    if cur:
        paragraphs.append(cur)
    footer_start = None
    for p_i, para in enumerate(paragraphs):
        if FOOTER_RE.match(para[0][1]):
            footer_start = p_i
            break
    footer_lines = [l for para in paragraphs[footer_start:] for _, l in para] if footer_start is not None else []
    body_paras = paragraphs[:footer_start] if footer_start is not None else paragraphs

    # BREAKING CHANGE 的檢查
    def check_breaking_line(line):
        """回傳 True 表示這是一行格式正確的 BREAKING CHANGE。"""
        if not re.match(r"^BREAKING[ -]CHANGE:", line):
            errors.append(f"`{line.split(':')[0].strip()}` 必須寫成全大寫的 `BREAKING CHANGE`（規則 12、15）。")
            return False
        if not re.match(r"^BREAKING[ -]CHANGE: \S", line):
            errors.append("`BREAKING CHANGE` 後面必須接冒號、空格和說明（規則 12）。")
            return False
        return True

    has_breaking_footer = False
    for para in body_paras:
        for _, line in para:
            if BREAKING_ANYCASE_RE.match(line) and check_breaking_line(line):
                errors.append("`BREAKING CHANGE:` 必須放在 footer 區，也就是和前面的內容之間空一行（規則 8、11）。")
    for line in footer_lines:
        if BREAKING_ANYCASE_RE.match(line) and check_breaking_line(line):
            has_breaking_footer = True

    # footer token 不可含空白
    for line in footer_lines:
        if SPACED_TOKEN_RE.match(line) and not BREAKING_ANYCASE_RE.match(line):
            token = line.split(":")[0]
            errors.append(f"footer token `{token}` 含有空白，應改用 `-`，例如 `{token.replace(' ', '-')}`（規則 9）。")

    # 摘要資訊
    breaking = bool(bang) or has_breaking_footer
    if breaking:
        impact = "MAJOR"
    elif ctype.lower() == "feat":
        impact = "MINOR"
    elif ctype.lower() == "fix":
        impact = "PATCH"
    else:
        impact = "無"
    info.append(f"type={ctype}  scope={scope if scope else '(無)'}  breaking={'是' if breaking else '否'}  SemVer 影響={impact}")
    if bang and not has_breaking_footer:
        info.append("使用了 `!` 但沒有 `BREAKING CHANGE:` footer：description 本身必須說明破壞了什麼（規則 13）。")
    if footer_lines:
        tokens = [FOOTER_RE.match(l).group("token") for l in footer_lines if FOOTER_RE.match(l)]
        info.append("footer: " + ", ".join(tokens))
    return errors, warnings, info


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    if argv[1] == "-":
        message = sys.stdin.read()
    else:
        with open(argv[1], encoding="utf-8") as f:
            message = f.read()
    errors, warnings, info = validate(message)
    for e in errors:
        print(f"ERROR: {e}")
    for w in warnings:
        print(f"WARN:  {w}")
    for i in info:
        print(f"INFO:  {i}")
    print("結果：" + ("不符合規範" if errors else "符合 Conventional Commits 1.0.0"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
