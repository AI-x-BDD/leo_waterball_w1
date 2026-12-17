---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

我們團隊大概 20 個工程師，現在用 GitFlow：有 develop、release/*、feature/* 分支。feature branch 通常要開一到兩週才合回 develop，每兩週從 develop 切 release，CI 完整跑一次大概 25 分鐘。主管想改成 trunk-based development，我該怎麼規劃轉換？
