# GitHub Copilotで使う

## プロジェクトへ導入

```bash
python3 scripts/build.py --bundle
python3 scripts/install_skill.py --target /path/to/project/.github/skills
```

プロジェクトの `.github/copilot-instructions.md` には、次の短い入口を追加します。

```text
図解作成時は .github/skills/fig-create/SKILL.md を読み、同梱のFIG Design System規格を適用する。
```

本リポジトリのCopilot指示は `AGENTS.md` を参照します。スキルの検出と指示ファイルの読込は、利用するCopilotの画面・モード・バージョンで確認してください。

確認日：2026-12-06。[公式：Agent skills](https://docs.github.com/en/copilot/concepts/customizations/agent-skills)・[公式：Copilot CLIへの追加](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills)。プロジェクトの `.github/skills/` を採用します。個人端末だけに配置したSkillがクラウド実行で利用されるとは扱いません。
