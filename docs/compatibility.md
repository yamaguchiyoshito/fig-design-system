# 製品仕様の確認記録

確認日：2026-12-06。ここには図解規格そのものではなく、各製品で参照資料を読み込ませるために確認した一次情報を置きます。製品の自動読込挙動は将来変わり得るため、導入先で一度確認してください。

| 対象 | 採用した方式 | 一次資料 |
| --- | --- | --- |
| Agent Skills | `SKILL.md` のname/descriptionと、必要時に読む参照資料 | [Specification](https://agentskills.io/specification) |
| Claude Code | `.claude/skills/`、CLAUDE.mdからの共通指示参照 | [Skills](https://code.claude.com/docs/en/skills)、[Memory](https://code.claude.com/docs/en/memory) |
| Codex | `.agents/skills/` とAGENTS.md | [Build skills](https://learn.chatgpt.com/docs/build-skills) |
| Copilot | `.github/skills/` とリポジトリ指示 | [Agent skills](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) |
| ChatGPT | プロジェクト内のファイルと指示 | [Projects](https://help.openai.com/en/articles/10169521-projects-in-chatgpt) |

本実装は上記の共通部分だけを利用します。特定モデルによる自動発火、プランをまたぐ導入、規格URLの自動取得、Memoryへの自動同期は適合条件にしません。
