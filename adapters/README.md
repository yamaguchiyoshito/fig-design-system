# AI・実行環境への導入

規格は共通です。各AIの入口だけを変えます。`AGENTS.md` をGitHubに置いたことと、別のAIがそのファイルを実際に読んだことは別に確認します。

| 環境 | 導入先・方式 | 手順 |
| --- | --- | --- |
| ChatGPT | 参照Markdown・プロジェクト指示・利用可能ならSkill | [ChatGPT](chatgpt/README.md) |
| Claude Code | `.claude/skills/fig-create/` | [Claude Code](claude-code/README.md) |
| Codex | `.agents/skills/fig-create/` | [Codex](codex/README.md) |
| GitHub Copilot | `.github/skills/fig-create/` | [Copilot](copilot/README.md) |
| その他のLLM / API | 参照バンドルを入力へ追加 | [汎用LLM](generic-llm/README.md) |

## 共通の配布物

`python3 scripts/build.py --all` で以下を生成します。

- `dist/fig-reference.md`：参照を一冊にしたMarkdown。ブラウズ機能がないAIにも渡せる。
- `dist/fig-create/`：規格・スキーマ・実行コードを含む自己完結したSkill。
- `dist/fig-create.skill.zip`：上記ディレクトリを配布するためのZIP。
- `dist/manifest.json`・`dist/SHA256SUMS`：適用版と配布物の検証情報。

導入後の確認指示は「このSkillの規格版、参照した意味文法、因果と時間順の扱いを教えて」。回答とファイルを照合します。自己申告だけで参照成功を判定しません。

導入・更新は版を固定して行います。ダウンロードしたアーカイブのハッシュは、同じReleaseの `SHA256SUMS` と照合してください。ハッシュの一致は内容の同一性であり、配布元の真正性そのものを保証しません。
