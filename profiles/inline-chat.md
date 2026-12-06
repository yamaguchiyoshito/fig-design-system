# チャット内プロファイル

**ID：`inline-chat` / 規格版：0.1.0。**

## 使用場面

ChatGPTを含むチャットで、本文の途中に図を提示する。

## 表現上の判断

小画面に縮めるための細字を採用しない。背景を明示して、ホストの明暗テーマに依存した文字消失を避ける。

## 配置と提供

実際に表示可能な形式を選ぶ。SVGが表示されない環境では、画像ファイル、対応するMermaid、関係表を使用し、表示できないSVGコードを実図版と呼ばない。

## 適用する値

値の正本は [design-tokens.json](../tokens/design-tokens.json) の基本値と `profiles.inline-chat` である。基本値へプロファイルの同名フィールドを再帰的に上書きする。文書に数値を複製せず、描画時にトークンを読む。

```bash
python3 scripts/fig.py render examples/01-knowledge-transfer/example.fig.json --format svg --profile inline-chat --output figure.svg
```

## 変更できない事項

- ノードの種類、関係の意味、矢印の方向、所属。
- 主張の種類、根拠の状態、出典。
- 数量を表さない図形へ数量的意味を加えること。
- キャプションと代替表から重要な条件を消すこと。

意味の変更が必要な場合は、プロファイルではなくFIG-IRを修正する。

関連：[視覚文法](../spec/visual-grammar.md)、[配色](../spec/color.md)、[タイポグラフィ](../spec/typography.md)。
