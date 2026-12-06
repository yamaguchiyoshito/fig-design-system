# 異なる領域への解法の転用

**問い：ある領域の解法を別の領域の活動にどう使うか。**

理論的な前提・入力・転用は、それぞれ異なる関係である。

## 生成済みの図

![規格に従って生成した図解](example.svg)

[SVGを開く](example.svg) · [関係表を読む](example.table.md) · [Mermaidのソース](example.mmd)

## 原本と期待結果

- [意味構造の原本](example.fig.json)
- 規格：0.1.0 / パターン：`dependency` / プロファイル：`editorial`
- 期待結果：SVG・Mermaid・関係表を生成できる。
- 教材として作成した入力であり、実在の出来事や測定結果を報告するものではない。

## 読み取る内容

数理領域の理論モデルが探索手順を支え、その探索手順と移動領域の経路モデルを経路計画へ入力する。

## 誤読を防ぐ要点

- 領域の囲い込みは所属を表す。囲いの面積は領域の規模を表さない。
- 依存の矢印は前提から、その前提で可能になる対象へ向く。

## 再生成

リポジトリのルートで実行する。

```bash
python3 scripts/fig.py validate examples/01-knowledge-transfer/example.fig.json
python3 scripts/fig.py render examples/01-knowledge-transfer/example.fig.json --format table --output examples/01-knowledge-transfer/example.table.md
python3 scripts/fig.py render examples/01-knowledge-transfer/example.fig.json --format svg --output examples/01-knowledge-transfer/example.svg
python3 scripts/fig.py render examples/01-knowledge-transfer/example.fig.json --format mermaid --output examples/01-knowledge-transfer/example.mmd
```

関係表は視覚表現が利用できない環境でも同じ主張を読むための出力である。自動検査への合格は、情報内容の真実性や読みやすさの保証ではない。
