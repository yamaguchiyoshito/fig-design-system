# 相互作用の方向を明示する

**問い：一方的な伝達と、互いに確認する行為をどう区別するか。**

双方向は双方からの作用を意味し、作用の強さが等しいことは意味しない。

## 生成済みの図

![規格に従って生成した図解](example.svg)

[SVGを開く](example.svg) · [関係表を読む](example.table.md) · [Mermaidのソース](example.mmd)

## 原本と期待結果

- [意味構造の原本](example.fig.yaml)
- 規格：0.1.0 / パターン：`network` / プロファイル：`vivia`
- 期待結果：SVG・Mermaid・関係表を生成できる。
- 教材として作成した入力であり、実在の出来事や測定結果を報告するものではない。

## 読み取る内容

作成者は説明資料を作り、確認者はその資料を読む。作成者と確認者は、互いに意図と解釈を確認する。

## 誤読を防ぐ要点

- interacts の双方向記号を、賛成・同意・対等性の証拠として読まない。
- 色は強調に使い、相互理解の確度を表す数値の代用にしない。

## 再生成

リポジトリのルートで実行する。

```bash
python3 scripts/fig.py validate examples/08-bidirectional-interaction/example.fig.yaml
python3 scripts/fig.py render examples/08-bidirectional-interaction/example.fig.yaml --format table --output examples/08-bidirectional-interaction/example.table.md
python3 scripts/fig.py render examples/08-bidirectional-interaction/example.fig.yaml --format svg --output examples/08-bidirectional-interaction/example.svg
python3 scripts/fig.py render examples/08-bidirectional-interaction/example.fig.yaml --format mermaid --output examples/08-bidirectional-interaction/example.mmd
```

関係表は視覚表現が利用できない環境でも同じ主張を読むための出力である。自動検査への合格は、情報内容の真実性や読みやすさの保証ではない。
