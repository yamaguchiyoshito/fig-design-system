# viviaプロファイル

**ID：`vivia` / 規格版：0.1.0。**

## 使用場面

個人の知識ノートで、図を記事と関連づけて再利用する。

## 表現上の判断

白を基調に、主題を深緑で扱う。所属と関係の意味を保持し、装飾的な発光や点滅を追加しない。

## 配置と提供

図IDを維持して記事と対応させる。新たな関連づけは、存在する事実と独自の仮説を区別して記録する。

## 適用する値

値の正本は [design-tokens.json](../tokens/design-tokens.json) の基本値と `profiles.vivia` である。基本値へプロファイルの同名フィールドを再帰的に上書きする。文書に数値を複製せず、描画時にトークンを読む。

```bash
python3 scripts/fig.py render examples/01-knowledge-transfer/example.fig.json --format svg --profile vivia --output figure.svg
```

## 変更できない事項

- ノードの種類、関係の意味、矢印の方向、所属。
- 主張の種類、根拠の状態、出典。
- 数量を表さない図形へ数量的意味を加えること。
- キャプションと代替表から重要な条件を消すこと。

意味の変更が必要な場合は、プロファイルではなくFIG-IRを修正する。

関連：[視覚文法](../spec/visual-grammar.md)、[配色](../spec/color.md)、[タイポグラフィ](../spec/typography.md)。
