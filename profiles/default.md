# 標準プロファイル

**ID：`default` / 規格版：0.1.0。**

## 使用場面

知識・技術・業務の構造を画面上で説明する。

## 表現上の判断

白背景と落ち着いた線色を使い、主要ラベルと補助ラベルの役割を分ける。

## 配置と提供

少数のノードで問いを絞り、情報を足す前に関係表で意味を確認する。

## 適用する値

値の正本は [design-tokens.json](../tokens/design-tokens.json) の基本値と `profiles.default` である。基本値へプロファイルの同名フィールドを再帰的に上書きする。文書に数値を複製せず、描画時にトークンを読む。

```bash
python3 scripts/fig.py render examples/01-knowledge-transfer/example.fig.json --format svg --profile default --output figure.svg
```

## 変更できない事項

- ノードの種類、関係の意味、矢印の方向、所属。
- 主張の種類、根拠の状態、出典。
- 数量を表さない図形へ数量的意味を加えること。
- キャプションと代替表から重要な条件を消すこと。

意味の変更が必要な場合は、プロファイルではなくFIG-IRを修正する。

関連：[視覚文法](../spec/visual-grammar.md)、[配色](../spec/color.md)、[タイポグラフィ](../spec/typography.md)。
