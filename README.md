# FIG Design System

**知識の意味を保って図にする。AIにも、人間にも、同じ規則を。**

ChatGPT・Claude Code・Codex・GitHub Copilotなどから共通利用する、日本語の図解規格と制作ツールです。形、線、色、配置、根拠の扱いを定義し、規格を読む入口、作例、検査、配布物を一つのリポジトリで管理します。

**バージョン：0.1.0。** 初期公開版です。仕様・作例・検査・生成処理を同梱しています。モデルをまたいだ実測比較は [評価台帳](evaluations/README.md)で別管理します。

[閲覧サイト](https://yamaguchiyoshito.github.io/fig-design-system/) · [バージョン別の配布物](https://github.com/yamaguchiyoshito/fig-design-system/releases) · [検証記録](docs/verification.md)

## 読む人・使うAIの入口

| 目的 | 最初に開く文書 |
| --- | --- |
| どんな規格か、作例を見たい | [利用開始ガイド](docs/getting-started.md)・[視覚言語の辞書](docs/visual-dictionary.md) |
| AIに図解を作らせたい | [AGENTS.md](AGENTS.md)・[fig-create](skills/fig-create/SKILL.md) |
| ChatGPTや別のAIへ導入したい | [製品別の導入方法](adapters/README.md) |
| 図の意味をレビューしたい | [意味文法](spec/semantic-grammar.md)・[主張と根拠](spec/epistemic-grammar.md) |
| SVGを生成したい | 下記の実行例・[レンダラー](renderers/README.md) |
| 規格を変更したい | [CONTRIBUTING](CONTRIBUTING.md)・[版管理](docs/governance.md) |

## 最小の使い方

Python 3.11以上とGraphvizが必要です。ドキュメントサイトの生成にはPandocも使います。

```bash
git clone https://github.com/yamaguchiyoshito/fig-design-system.git
cd fig-design-system
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt

# Ubuntu / WSLで描画・サイト生成に必要な実行環境
sudo apt-get install graphviz pandoc fonts-noto-cjk

# 全作例の内容・参照・根拠表示を検査する
python3 scripts/fig.py validate

# 作例・配布ファイル・HTMLサイトを生成する
python3 scripts/build.py --all

# 検査一式
python3 scripts/check.py
python3 -m unittest discover -s tests -v
```

macOSでは `brew install graphviz pandoc` を利用できます。WindowsはWSLで同じ手順を利用できます。日本語フォントがない環境ではNoto Sans CJK JP等を追加してください。

生成後は `site/index.html` を開くか、`python3 -m http.server 8000 --directory site` で表示します。文書サイトは外部CDN・解析サービス・サーバー側処理を使いません。

## 実装範囲

| 項目 | v0.1.0の範囲 |
| --- | --- |
| 共通規格 | 意味、視覚、主張と根拠、構図、文字、色、注記、適合判定 |
| 図解パターン | 構造・因果・依存・時系列・比較・ネットワーク・階層・循環・マトリクス・変容 |
| プロファイル | default・editorial・presentation・vivia・inline-chat |
| AIの入口 | AGENTS.md、CLAUDE.md、Copilot指示、Agent Skill、5環境の導入文書 |
| FIG-IR | JSON/YAML、JSON Schema、ID・参照・根拠・包含循環の検査 |
| 自動描画 | グラフ系7パターンのSVG・Mermaid、全パターンの関係表 |
| 配布 | 一冊にまとめた参照Markdown、自己完結したSkill、HTMLサイト、ハッシュ付きmanifest |
| 評価 | 正例・反例、実行テスト、図のレビュー項目、モデル別比較の課題と記録形式 |

時系列・比較・マトリクスは規格・制作ガイドの対象ですが、v0.1.0の自動SVG/Mermaidレンダラーでは扱いません。時間軸の間隔、数値チャート、任意座標、アニメーションも自動生成対象外です。該当する図は対応するパターンの手順で作り、未対応の変換は明示的にエラーにします。

## 正本と生成物

| 正本 | 役割 |
| --- | --- |
| `spec/` | 規則IDで参照できる必須・推奨事項 |
| `schema/` | FIG-IRの機械検査可能な構造 |
| `tokens/design-tokens.json` | 色・サイズ・余白等の値 |
| `patterns/`・`profiles/` | 適用条件と表現上の制約 |
| `skills/fig-create/SKILL.md` | AIの制作手順 |
| `examples/` | 意味構造の入力と、判断理由を説明する作例 |

`build/`・`dist/`・`site/`は自動生成されます。配布版の参照資料やSkill内の規格コピーはビルド生成物であり、手編集しません。各成果物の由来は `dist/manifest.json` と `dist/SHA256SUMS` で確認できます。

## 運用上の判断

- 時間の前後、成立条件、因果関係を区別します。
- 主張の種類と根拠の状態を独立して記述します。観測であっても根拠が争われる場合があります。
- 関係はノードとは独立した主張です。事実を二つ並べても、その因果が確認されたことにはしません。
- 文字数に合わせた箱の大きさは数量を意味しません。数量を描く場合は尺度・単位・対象期間が必要です。
- スキーマが検査するのは構造と参照整合性です。出典の妥当性、因果の真偽、読者の理解は別にレビューします。
- 規格URLをMemoryに入れただけで、すべてのAIが毎回読み込むと仮定しません。適用版と参照元を記録します。

## ライセンス・出典

このリポジトリのコード・規格・オリジナル作例は [MIT License](LICENSE)。参照先の一次資料はそれぞれの権利者に帰属します。外部仕様の調査日とリンクは [互換性資料](docs/compatibility.md)を参照してください。
