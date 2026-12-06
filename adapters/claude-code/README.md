# Claude Codeで使う

## プロジェクトへ導入

本リポジトリでビルドした `dist/fig-create/` を、使用するプロジェクトの `.claude/skills/fig-create/` へ配置します。

```bash
python3 scripts/build.py --bundle
python3 scripts/install_skill.py --target /path/to/project/.claude/skills
```

このスクリプトは、指定先に `fig-create/` が存在すれば停止します。既存Skillを自動上書きしません。

本リポジトリ自体を作業する場合、`CLAUDE.md` から `AGENTS.md` の共通指示を参照します。別プロジェクトではそのプロジェクトの `CLAUDE.md` に、図解時に `fig-create` を使う旨を追加します。

```text
/fig-create 因果関係と時間的先行の違いを、架空の例で1枚の図にしてください。
```

初回は読み込んだ `SKILL.md` と規格版を確認してください。組織ポリシーやクラウド実行では読込対象が異なる場合があります。

確認日：2026-12-06。[公式：Skills](https://code.claude.com/docs/en/skills)・[公式：Memory](https://code.claude.com/docs/en/memory)。プロジェクト用は `.claude/skills/`。個人用 `~/.claude/skills/` は別端末やクラウドへそのまま引き継がれるとは扱いません。
