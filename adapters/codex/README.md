# Codexで使う

## プロジェクトへ導入

```bash
python3 scripts/build.py --bundle
python3 scripts/install_skill.py --target /path/to/project/.agents/skills
```

`fig-create/` 配下を省略せず配置します。`SKILL.md` 一枚だけをコピーすると参照資料とスクリプトが失われます。既存の同名Skillがある場合、インストーラーは停止します。

```text
Use $fig-create to explain knowledge transfer with a Japanese SVG figure and a caption.
```

本リポジトリで作業するCodexには、ルートの `AGENTS.md` が共通指示です。別リポジトリを使うCodexが、このリポジトリの `AGENTS.md` を自動参照するとは仮定しません。

確認日：2026-12-06。[公式：Build skills](https://learn.chatgpt.com/docs/build-skills)。ローカルCodexは `.agents/skills/` 等の対応ディレクトリから読み込みます。管理されたChatGPT環境の導入方法は、その環境のSkill機能に従ってください。
