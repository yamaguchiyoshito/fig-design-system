# 記事・読み物プロファイル

**ID：`editorial` / 規格版：0.1.0。**

## 使用場面

記事、研究ノート、解説資料で、本文と図を一緒に読む。

## 表現上の判断

紙面に近い背景色と広めの余白を使う。細い線と余白の変更だけで意味を変えない。

## 配置と提供

図の前に問い、図の後に解釈を置く。キャプションに本文の結論を丸ごと重複させない。

## 適用する値

値の正本は [design-tokens.json](../tokens/design-tokens.json) の基本値と `profiles.editorial` である。基本値へプロファイルの同名フィールドを再帰的に上書きする。文書に数値を複製せず、描画時にトークンを読む。

```bash
python3 scripts/fig.py render examples/01-knowledge-transfer/example.fig.json --format svg --profile editorial --output figure.svg
```

## 変更できない事項

- ノードの種類、関係の意味、矢印の方向、所属。
- 主張の種類、根拠の状態、出典。
- 数量を表さない図形へ数量的意味を加えること。
- キャプションと代替表から重要な条件を消すこと。

意味の変更が必要な場合は、プロファイルではなくFIG-IRを修正する。

関連：[視覚文法](../spec/visual-grammar.md)、[配色](../spec/color.md)、[タイポグラフィ](../spec/typography.md)。
